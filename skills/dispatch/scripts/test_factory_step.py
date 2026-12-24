"""factory_step with stage-log writes that fail: the next factory_step in the same process retries
what is unlogged, and the exit report names every stage still unlogged, in order."""
import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import launch  # noqa: E402
import loop_record  # noqa: E402

TICKET = 'sk-replay'


class FactoryStepFailureTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.loop = Path(temp.name) / 'loop.md'
        self.loop.write_text(f'# Loop: {TICKET}\n\n- Tickets: {TICKET}\n')
        self.calls = 0
        self.fail_calls = set()  # record_stage call numbers that fail
        self.docket_stage = None
        launch._UNLOGGED.clear()
        self.addCleanup(launch._UNLOGGED.clear)

        def fake_docket(*args):
            if args[:3] == ('doc', 'path', 'loop'):
                return f'{self.loop}\n'
            if args[0] == 'show':
                return json.dumps({'stage': self.docket_stage})
            if args[0] == 'stage':
                self.docket_stage = args[2]
                return ''
            raise AssertionError(args)

        real_record_stage = loop_record.record_stage

        def failing_record_stage(*args, **kwargs):
            self.calls += 1
            if self.calls in self.fail_calls:
                raise ValueError('docket stage timed out')
            return real_record_stage(*args, **kwargs)

        for patch in (
            mock.patch.object(loop_record, '_docket', fake_docket),
            mock.patch.object(loop_record, 'check_coordinator', lambda address: None),
            mock.patch.object(loop_record, 'record_stage', failing_record_stage),
            mock.patch.object(launch, 'document', lambda ticket, kind: self.loop),
            mock.patch.dict(os.environ, {'HC_TERMINAL_ID': 't1'}),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def entries(self):
        return loop_record.parse_stage_log(self.loop.read_text())

    def stage(self):
        return loop_record.current_stage(self.entries())

    def step(self, procedure):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            launch.factory_step(TICKET, procedure, reason='r', evidence='e')
        return err.getvalue()

    def process_exit(self):
        """The process ends: its recovery is printed. Returns the printed text."""
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            launch.report_unlogged()
        return err.getvalue()

    def fail_write(self, nth=1):
        self.fail_calls.add(self.calls + nth)

    @staticmethod
    def printed_stages(text):
        """The --to stage of each printed recovery command, in print order."""
        stages = []
        for line in text.splitlines():
            if 'loop_record.py" stage ' in line:
                words = shlex.split(line.split('loop_record.py" ', 1)[1])
                stages.append(words[words.index('--to') + 1])
        return stages

    def run_printed(self, text):
        """The coordinator runs each printed stage command, in order, before its next procedure."""
        for line in text.splitlines():
            if 'loop_record.py" stage ' in line:
                words = shlex.split(line.split('loop_record.py" ', 1)[1])
                loop_record.record_stage(TICKET, words[words.index('--to') + 1],
                                         reason='r', evidence='e', foreman='t1')

    def test_failed_second_write_leaves_every_remaining_stage_for_the_exit_report(self):
        self.step('prepare')
        self.step('launch')
        self.process_exit()
        self.fail_write(2)
        self.step('publish visible')  # build -> review -> try-it -> publish; the second write fails
        self.assertEqual(self.stage(), 'review')
        self.assertEqual(self.printed_stages(self.process_exit()), ['try-it', 'publish'])

    def test_printed_recovery_run_in_order_brings_the_log_to_the_procedure_end(self):
        self.step('prepare')
        self.step('launch')
        self.process_exit()
        self.fail_write(2)
        self.step('publish visible')
        self.run_printed(self.process_exit())
        self.assertEqual(self.stage(), 'publish')
        self.assertEqual(self.docket_stage, 'publish')
        self.step('published')  # a later procedure, in a new process, logs on-graph
        self.assertEqual(self.stage(), 'merge-approval')
        self.assertTrue(all(e['graph'] == 'allowed' for e in self.entries()))

    def test_later_procedures_log_on_graph_after_a_failed_write(self):
        self.fail_write(1)
        self.step('prepare')  # the first write fails: both stages are unlogged
        self.assertEqual(self.printed_stages(self.process_exit()), ['select', 'prepare'])
        self.assertEqual(self.entries(), [])
        self.run_printed('python3 "$D/loop_record.py" stage %s --to select --reason r --evidence e\n'
                         'python3 "$D/loop_record.py" stage %s --to prepare --reason r --evidence e' % (TICKET, TICKET))
        self.step('launch')
        self.assertEqual(self.stage(), 'build')
        self.step('abandoned')
        self.step('prepare')  # a later prepare, after the build ended
        self.assertEqual([(e['from'], e['to']) for e in self.entries()][-2:],
                         [('start', 'select'), ('select', 'prepare')])
        self.assertTrue(all(e['graph'] == 'allowed' for e in self.entries()))

    def test_failed_prepare_write_under_self_is_logged_by_launch_retry(self):
        # go --self: prepare and launch run in one process, so the coordinator never runs a printed command between them.
        self.fail_write(2)
        self.step('prepare')  # select is logged; the prepare write fails
        self.assertEqual(self.stage(), 'select')
        self.step('launch')  # the retry logs prepare, then launch logs build
        self.assertEqual(self.stage(), 'build')
        self.assertEqual(self.docket_stage, 'build')
        self.assertEqual(self.process_exit(), '')
        self.assertEqual([(e['from'], e['to']) for e in self.entries()],
                         [('start', 'select'), ('select', 'prepare'), ('prepare', 'build')])
        self.assertTrue(all(e['graph'] == 'allowed' for e in self.entries()))

    def test_failed_write_warns_at_once_naming_the_stage_without_a_command(self):
        self.fail_write(2)
        err = self.step('prepare')  # select is logged; the prepare write fails
        self.assertIn('stage log not written for sk-replay', err)
        self.assertIn('stage prepare is not in the log yet', err)
        self.assertIn('retries it at its next stage-log step', err)
        self.assertNotIn('loop_record.py', err)  # no command: the retry may log it
        # A killed process never reaches its exit report, so the warning above is what the coordinator reads.
        self.assertEqual(self.printed_stages(self.process_exit()), ['prepare'])

    def test_double_failure_prints_the_recovery_for_both_stages(self):
        self.fail_write(2)  # the prepare write
        self.fail_write(3)  # the launch retry of prepare
        self.step('prepare')
        self.step('launch')
        self.assertEqual(self.stage(), 'select')
        self.assertEqual(self.printed_stages(self.process_exit()), ['prepare', 'build'])
        self.assertEqual(self.stage(), 'select')
        self.assertFalse(any(e['graph'] == 'off-graph' for e in self.entries()))


SHA = 'f' * 40


class FactoryStepHeadTest(FactoryStepFailureTest):
    def test_retry_records_one_verdict_at_the_review_boundary(self):
        self.step('prepare')
        self.step('launch')
        self.fail_write(1)  # The transition into review is pending.
        self.fail_write(3)  # The first attempt to leave review also fails.
        with contextlib.redirect_stderr(io.StringIO()):
            launch.factory_step(TICKET, 'publish visible', reason='r', evidence='e', head=SHA,
                                review=('pass', 'review.md'))
        self.step('published')
        self.step('published')
        self.assertEqual(self.stage(), 'merge-approval')
        entry, = [e for e in self.entries() if e['kind'] == 'check']
        self.assertEqual((entry['check'], entry['head'], entry['stage'], entry['result']),
                         ('review', SHA, 'review', 'pass'))

    def test_review_and_publish_moves_carry_the_head_others_do_not(self):
        self.step('prepare')
        self.step('launch')
        with contextlib.redirect_stderr(io.StringIO()):
            launch.factory_step(TICKET, 'publish', reason='r', evidence='e', head=SHA)
        heads = {(e['from'], e['to']): e.get('head') for e in self.entries()}
        self.assertEqual(heads[('build', 'review')], SHA)
        self.assertEqual(heads[('review', 'publish')], SHA)
        self.assertEqual([k for k, v in heads.items() if v], [('build', 'review'), ('review', 'publish')])

    def test_a_missing_head_warns_and_logs_without_one(self):
        self.step('prepare')
        self.step('launch')
        err = self.step('publish')
        self.assertIn('no head given for build -> review', err)
        self.assertEqual(self.stage(), 'publish')
        self.assertTrue(all('head' not in e for e in self.entries()))

    def test_a_failed_write_keeps_the_head_for_the_printed_command(self):
        self.step('prepare')
        self.step('launch')
        self.process_exit()
        self.fail_write(2)  # review is logged with its head; the publish write fails
        with contextlib.redirect_stderr(io.StringIO()):
            launch.factory_step(TICKET, 'publish', reason='r', evidence='e', head=SHA)
        err = self.process_exit()
        self.assertIn(f'--head {SHA}', err)
        self.assertEqual(self.printed_stages(err), ['publish'])

    def test_retry_keeps_the_pull_pin_queued_behind_an_unlogged_publish(self):
        self.step('prepare')
        self.step('launch')
        self.fail_write(2)  # review is logged; publish fails
        self.fail_write(3)  # publish still fails when 'published' retries it
        pull = 'https://github.com/test/demo/pull/1'
        pin = dict(pull=pull, head=SHA, target='main', base='b' * 40)
        with contextlib.redirect_stderr(io.StringIO()):
            launch.factory_step(TICKET, 'publish', reason='r', evidence='e', head=SHA)
            launch.factory_step(TICKET, 'published', reason='r', evidence=f'{pull} at {SHA}', pull_pin=pin)
        self.assertEqual(self.stage(), 'review')
        self.step('approved')  # retries both pending moves before logging integrate
        self.assertEqual(self.stage(), 'integrate')
        pinned = [e for e in self.entries() if 'pull_pin' in e]
        self.assertEqual(len(pinned), 1)
        self.assertEqual((pinned[0]['from'], pinned[0]['to'], pinned[0]['pull_pin']),
                         ('publish', 'merge-approval', pin))

    def test_a_retry_in_the_same_process_logs_the_head(self):
        self.step('prepare')
        self.step('launch')
        self.fail_write(2)  # review is logged; the publish write fails
        with contextlib.redirect_stderr(io.StringIO()):
            launch.factory_step(TICKET, 'publish', reason='r', evidence='e', head=SHA)
            launch.factory_step(TICKET, 'published', reason='r', evidence='e')  # retries publish first
        publish = [e for e in self.entries() if e['to'] == 'publish'][0]
        self.assertEqual(publish.get('head'), SHA)


if __name__ == '__main__':
    unittest.main()
