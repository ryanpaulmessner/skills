import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('instruct.py').resolve()
QUESTION = 'x-q-0123456789abcdef'
ACCEPTANCE = '2026-12-21T12:00:00Z#1'
FAKE = r'''
import json, os, sys
from pathlib import Path
root = Path.cwd()
a = sys.argv[1:]
notes = root/'notes'
with open('calls', 'a') as f: print(' '.join([Path(sys.argv[0]).name, *a]), file=f)
if Path(sys.argv[0]).name == 'docket':
    ticket = dict(id='x-1', status=os.getenv('STATUS', 'in_progress'), body=notes.read_text())
    if a[0] == 'note':
        if os.getenv('FAIL_SAVE'): sys.exit(1)
        if os.getenv('DROP_NOTE'): sys.exit(0)
        with notes.open('a') as f: print('- 2026-01-01 user: '+a[2], file=f)
    elif a[0] == 'show': print(json.dumps(ticket))
    elif a[0] == 'ls': print(json.dumps([ticket]))
    elif a[:3] == ['doc','path','loop']: print(root/'builds/x-1/loop.md')
    elif a == ['instruction', 'list', 'x-1', '--json']:
        print(Path('instructions.json').read_text())
    elif a[:2] == ['instruction', 'outcome']:
        assert a[3:5] == ['--acceptance', '2026-12-21T12:00:00Z#1']
        assert a[5:] == ['--detail', 'Retirement confirmed', '--json']
        path = Path('instructions.json')
        row, = json.loads(path.read_text())
        assert a[2] == row['id'] and row['state'] == 'pending'
        row['state'] = 'handled'
        path.write_text(json.dumps([row]))
        print(json.dumps(row))
    elif a[:2] == ['hold', '--list']: print((root/'holds').read_text())
    elif a[0] == 'hold':
        target = a[a.index('--waits-on')+1] if '--waits-on' in a else 'rescope'
        (root/'holds').write_text(json.dumps({a[1]: dict(waits_on=target, reason=a[a.index('--reason')+1])}))
    elif a[0] == 'release':
        if os.getenv('FAIL_RELEASE'): sys.exit(1)
        (root/'holds').write_text('{}')
    else: sys.exit(2)
else:
    coord = dict(address='t1', state='live', cwd=str(root), labels=dict(role='coordinator'))
    build = dict(address='t2', state='live', cwd=str(root/os.getenv('TREE','work')),
                 labels=dict(ticket='x-1'), status=dict(app='pi',state='idle' if Path('interrupted').exists() else 'working'))
    if a[0]=='ls':
        rows = [coord] if 'role=coordinator' in a else [build]
        if os.getenv('TWO'): rows.append(dict(build,address='t3'))
        if 'role=issue-chat' in a: rows = []
        if os.getenv('ISSUE_CHAT') and ('ticket=x-1' in a or 'role=issue-chat' in a):
            rows.append(dict(address='t4', state='live', cwd=str(root)))
        print(json.dumps(dict(terminals=rows)))
    elif a[0]=='get': print(json.dumps(coord if a[1]=='t1' else build))
    elif a[0]=='send': sys.exit(int(os.getenv('FAIL_WAKE',0)))
    elif a==['interrupt','t2']: Path('interrupted').touch()
    else: sys.exit(2)
'''


class Instructions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=tmp.name, XDG_DATA_HOME=tmp.name,
                        PATH=tmp.name+os.pathsep+os.environ['PATH'])
        subprocess.run(['git','init','-q'], cwd=self.root, env=self.env, check=True)
        for tool in ('hc','docket'):
            path = self.root/tool
            path.write_text(f'#!{sys.executable}\n'+FAKE)
            path.chmod(0o755)
        (self.root/'work').mkdir()
        self.holds = self.root/'holds'
        self.holds.write_text('{}')
        self.notes = self.root/'notes'
        self.notes.write_text('## Notes\n')
        self.calls = self.root/'calls'
        self.loop = self.root/'builds/x-1/loop.md'

    def cli(self, *args, fail=False):
        p = subprocess.run([sys.executable,'-I',SCRIPT,*args], cwd=self.root, env=self.env,
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode != 0, fail, p.stdout+p.stderr)
        return (p.stdout+p.stderr).strip()

    def new(self, *args, **kw):
        result = self.cli('new','x-1','--text','change export',*args,**kw)
        if not kw:
            self.assertTrue(result.startswith('recorded '), result)
        return result

    def build(self):
        self.loop.parent.mkdir(parents=True)
        self.loop.write_text('# Loop: x-1\n- Tickets: x-1\n- Worktree: ~/work\n'
                             '- Fix rounds: 1\n- Terminal: t2\n')

    def typed_abandon(self):
        self.build()
        brief = self.loop.parent/'brief.md'
        with self.loop.open('a') as loop:
            loop.write(f'- Brief: {brief}\n')
        return dict(id=QUESTION, kind='abandon', ticket='x-1', reason='Scope changed',
                    build=dict(brief=str(brief), terminal='t2'), acceptance=ACCEPTANCE, state='pending')

    def abandon_outcome(self, **kwargs):
        return self.cli('abandon-outcome', 'x-1', QUESTION, '--acceptance', ACCEPTANCE,
                        '--detail', 'Retirement confirmed', **kwargs)

    def test_abandon_outcome_records_only_the_typed_outcome(self):
        row = self.typed_abandon()
        records = self.root/'instructions.json'
        records.write_text(json.dumps([row]))
        self.assertEqual(json.loads(self.abandon_outcome()), dict(row, state='handled'))
        self.assertEqual(json.loads(records.read_text()), [dict(row, state='handled')])
        self.assertEqual(self.notes.read_text(), '## Notes\n')

    def test_abandon_outcome_refuses_changes_since_the_board_read(self):
        row = self.typed_abandon()
        records = self.root/'instructions.json'
        for rows in ([], [dict(row, id='x-q-fedcba9876543210')], [dict(row, acceptance='new#2')],
                     [dict(row, state='stale')], [dict(row, state='handled')],
                     [dict(row, build=dict(row['build'], terminal='t3'))],
                     [dict(row, build=dict(row['build'], brief=str(self.loop.parent/'brief-r2.md')))]):
            with self.subTest(rows=rows):
                records.write_text(json.dumps(rows))
                self.assertIn('refused: ', self.abandon_outcome(fail=True))
                self.assertEqual(json.loads(records.read_text()), rows)
        self.assertNotIn('docket instruction outcome', self.calls.read_text())
        self.assertEqual(self.notes.read_text(), '## Notes\n')

    def test_ticket_status_json_lists_instructions_in_note_order(self):
        self.notes.write_text(
            '## Notes\n'
            '- 2026-12-21 user: [instruction stop-1 stop round 2 terminal t2] Stop the build.\n'
            '- 2026-12-22 user: [instruction resume-1] '
            'Owner (2026-12-22, owner-chat): "resume". Lift the hold and carry on.\n'
            '- 2026-12-22 user: [instruction change-1] Change the export.\n'
            '- 2026-12-22 user: [instruction stop-1 seen] Acknowledged.\n'
        )
        self.assertEqual(json.loads(self.cli('status', 'x-1', '--json')), [
            dict(id='stop-1', kind='stop', status='seen', round='2', terminal='t2',
                 order=3, created_order=0, binding=True),
            dict(id='resume-1', kind='ordinary', status='recorded', round=None, terminal=None,
                 order=1, created_order=1, binding=None),
            dict(id='change-1', kind='ordinary', status='recorded', round=None, terminal=None,
                 order=2, created_order=2, binding=None),
        ])
        self.assertEqual(self.calls.read_text().splitlines(), ['docket show x-1 --json'])

    def test_ticket_status_json_without_instructions(self):
        self.assertEqual(json.loads(self.cli('status', 'x-1', '--json')), [])

    def test_ticket_status_json_stop_stops_binding_when_resume_is_done(self):
        self.notes.write_text(
            '## Notes\n'
            '- 2026-12-21 user: [instruction stop-1 stop round 1 terminal t2] Stop.\n'
            '- 2026-12-21 user: [instruction stop-1 done] Held.\n'
            '- 2026-12-22 user: [instruction resume-1] resume x-1\n'
            '- 2026-12-22 user: [instruction resume-1 acting] Resuming.\n'
        )
        before = json.loads(self.cli('status', 'x-1', '--json'))
        self.assertIs(before[0]['binding'], True)
        with self.notes.open('a') as notes:
            notes.write('- 2026-12-22 user: [instruction resume-1 done] Confirmed.\n')
        self.assertEqual(json.loads(self.cli('status', 'x-1', '--json')), [
            dict(id='stop-1', kind='stop', status='done', round='1', terminal='t2',
                 order=1, created_order=0, binding=False),
            dict(id='resume-1', kind='resume', status='done', round=None, terminal=None,
                 order=4, created_order=2, binding=None),
        ])

    def test_ticket_status_json_distinguishes_resume_created_before_stop_done(self):
        stop = '- 2026-12-21 user: [instruction stop-1 stop round 1 terminal t2] Stop.\n'
        stop_seen = '- 2026-12-21 user: [instruction stop-1 seen] Acknowledged.\n'
        resume_seen = '- 2026-12-21 user: [instruction resume-1 seen] Acknowledged.\n'
        done = '- 2026-12-21 user: [instruction stop-1 done] Held.\n'
        resume = '- 2026-12-21 user: [instruction resume-1] resume x-1\n'
        acting = '- 2026-12-21 user: [instruction resume-1 acting] Resuming.\n'

        self.notes.write_text('## Notes\n' + stop + stop_seen + done + resume + acting)
        after_output = self.cli('status', 'x-1', '--json')
        self.notes.write_text('## Notes\n' + stop + resume + done + resume_seen + acting)
        before_output = self.cli('status', 'x-1', '--json')

        self.assertNotEqual(after_output, before_output)
        stop_after, resume_after = json.loads(after_output)
        stop_before, resume_before = json.loads(before_output)
        self.assertGreater(resume_after['created_order'], stop_after['order'])
        self.assertLess(resume_before['created_order'], stop_before['order'])

    def test_instruction_status_text_keeps_evidence(self):
        self.notes.write_text(
            '## Notes\n'
            '- 2026-12-22 user: [instruction change-1] Change the export.\n'
            '- 2026-12-22 user: [instruction change-1 done] Export verified.\n'
        )
        self.assertEqual(self.cli('status', 'change-1'), 'done change-1 x-1 Export verified.')

    def test_delivery_and_outcomes(self):
        key = self.new().split()[1]
        self.assertIn(f'[instruction {key}] change export', self.notes.read_text())
        self.assertEqual([s for s in self.calls.read_text().splitlines() if s.startswith('hc send')],
                         [f'hc send t1 [instruction {key}] x-1'])
        self.assertIn('recorded', self.cli('status',key))
        def outcome(value, **kw):
            return self.cli('outcome','x-1',key,value,'--evidence','lookup confirmed',**kw)
        outcome('done', fail=True)
        self.assertFalse(self.loop.exists())
        for value in ('seen','acting','paused','seen','acting','done'):
            outcome(value)
            self.assertIn(value, self.cli('status', key))
            self.assertIn(f'[instruction {key} {value}] lookup confirmed', self.notes.read_text())
        self.assertFalse((self.root/'builds').exists())
        self.assertNotIn('docket doc', self.calls.read_text())
        outcome('acting',fail=True)
        self.assertEqual(json.loads(self.cli('pending','--json')),[])

    def test_failed_save_and_missed_wake(self):
        self.env['FAIL_SAVE']='1'
        self.assertIn('unsaved',self.new(fail=True))
        self.assertNotIn('hc send',self.calls.read_text())
        del self.env['FAIL_SAVE']
        self.env['FAIL_WAKE']='1'
        result = self.new()
        self.assertIn('wake failed',result)
        self.assertIn(result.split()[1],self.cli('pending'))

    def test_stop_with_issue_chat(self):
        self.build()
        self.env['ISSUE_CHAT'] = '1'
        key = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', key)
        interrupts = [line for line in self.calls.read_text().splitlines() if line.startswith('hc interrupt')]
        self.assertEqual(interrupts, ['hc interrupt t2'])

    def test_stop_once(self):
        self.build()
        key = self.new('--stop').split()[1]
        self.assertIn(f'[instruction {key} stop round 2 terminal t2]',self.notes.read_text())
        self.assertFalse((self.root/'interrupted').exists())
        for _ in range(2): self.cli('stop','x-1',key)
        calls = self.calls.read_text()
        self.assertEqual(calls.count('hc interrupt t2'),1)
        self.assertEqual(calls.count('docket hold x-1'),1)
        self.assertIn(f'[instruction {key} done] t2 state=live status=idle held', self.notes.read_text())
        self.assertNotIn('Instruction:', self.loop.read_text())
        attempt = calls.index(f'docket note x-1 [instruction {key} acting]')
        self.assertLess(calls.index('docket show x-1', attempt), calls.index('hc interrupt'))
        self.assertIn('done',self.cli('status',key))

    def test_stop_holds_without_owner_step_until_resume(self):
        self.build()
        key = self.new('--stop').split()[1]

        def submission(blocked):
            result = subprocess.run([sys.executable, '-c', 'import instruct; instruct.check_stops(["x-1"])'],
                                    cwd=self.root, env=dict(self.env, PYTHONPATH=str(SCRIPT.parent)),
                                    capture_output=True, text=True, timeout=10)
            if blocked:
                self.assertIn(f'stop {key} blocks submission', result.stderr)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)

        submission(True)
        self.cli('stop', 'x-1', key)
        submission(True)
        holds = json.loads(self.holds.read_text())
        self.assertEqual(holds['x-1']['waits_on'], f'instruction:{key}')
        self.assertIn('say "resume x-1" in chat', holds['x-1']['reason'])
        holds['x-1']['reason'] = 'Edited for clarity'
        self.holds.write_text(json.dumps(holds))
        resume = self.cli('new', 'x-1', '--text', 'resume x-1').split()[1]
        self.cli('outcome', 'x-1', resume, 'acting', '--evidence', 'resuming')
        submission(True)
        self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'confirmed')
        submission(False)
        self.assertEqual(json.loads(self.holds.read_text()), {})

    def test_resume_done_replay_releases_interrupted_hold(self):
        self.build()
        stop = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', stop)
        resume = self.cli('new', 'x-1', '--text', 'resume x-1').split()[1]
        self.cli('outcome', 'x-1', resume, 'acting', '--evidence', 'resuming')
        self.env['FAIL_RELEASE'] = '1'
        failure = self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'confirmed', fail=True)
        self.assertIn("('docket', 'release', 'x-1')", failure)
        del self.env['FAIL_RELEASE']
        self.assertEqual(json.loads(self.holds.read_text())['x-1']['waits_on'], f'instruction:{stop}')
        recorded = self.notes.read_text()
        self.assertIn(f'[instruction {resume} done] confirmed', recorded)

        self.assertEqual(self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'retried'),
                         f'done {resume}')
        self.assertEqual(json.loads(self.holds.read_text()), {})
        self.assertEqual(self.notes.read_text(), recorded)

        self.env['FAIL_RELEASE'] = '1'
        self.assertEqual(self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'retried again'),
                         f'done {resume}')
        self.assertEqual(json.loads(self.holds.read_text()), {})
        self.assertEqual(self.notes.read_text(), recorded)

    def test_prose_resume_done_replay_releases_interrupted_hold(self):
        self.build()
        stop = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', stop)
        text = 'Owner (2026-12-22, owner-chat): "resume". Lift the hold and carry on.'
        resume = self.cli('new', 'x-1', '--text', text).split()[1]
        self.cli('outcome', 'x-1', resume, 'acting', '--evidence', 'resuming')
        self.env['FAIL_RELEASE'] = '1'
        failure = self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'confirmed', fail=True)
        self.assertIn("('docket', 'release', 'x-1')", failure)
        del self.env['FAIL_RELEASE']
        self.assertEqual(json.loads(self.holds.read_text())['x-1']['waits_on'], f'instruction:{stop}')
        recorded = self.notes.read_text()
        self.assertIn(f'[instruction {resume} done] confirmed', recorded)

        self.assertEqual(self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'retried'),
                         f'done {resume}')
        self.assertEqual(json.loads(self.holds.read_text()), {})
        self.assertEqual(self.notes.read_text(), recorded)

    def test_ordinary_done_replay_does_not_release_stop_hold(self):
        key = self.new().split()[1]
        self.cli('outcome', 'x-1', key, 'acting', '--evidence', 'working')
        self.cli('outcome', 'x-1', key, 'done', '--evidence', 'confirmed')
        self.build()
        stop = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', stop)
        recorded = self.notes.read_text()
        holds = self.holds.read_text()
        self.assertEqual(json.loads(holds)['x-1']['waits_on'], f'instruction:{stop}')

        self.assertEqual(self.cli('outcome', 'x-1', key, 'done', '--evidence', 'retried'),
                         f'done {key}')
        self.assertEqual(self.notes.read_text(), recorded)
        self.assertEqual(self.holds.read_text(), holds)

    def test_resume_done_replay_leaves_replacement_hold(self):
        self.build()
        stop = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', stop)
        resume = self.cli('new', 'x-1', '--text', 'resume x-1').split()[1]
        self.cli('outcome', 'x-1', resume, 'acting', '--evidence', 'resuming')
        self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'confirmed')
        replacement = json.dumps({'x-1': {'waits_on': 'instruction:012345abcdef'}})
        self.holds.write_text(replacement)

        self.assertEqual(self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'retried'),
                         f'done {resume}')
        self.assertEqual(self.holds.read_text(), replacement)

    def test_resume_done_replay_does_not_release_while_new_stop_binds(self):
        self.build()
        stop = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', stop)
        resume = self.cli('new', 'x-1', '--text', 'resume x-1').split()[1]
        self.cli('outcome', 'x-1', resume, 'acting', '--evidence', 'resuming')
        self.env['FAIL_RELEASE'] = '1'
        self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'confirmed', fail=True)
        del self.env['FAIL_RELEASE']
        self.new('--stop')
        holds = self.holds.read_text()
        self.assertEqual(json.loads(holds)['x-1']['waits_on'], f'instruction:{stop}')

        self.assertEqual(self.cli('outcome', 'x-1', resume, 'done', '--evidence', 'retried'),
                         f'done {resume}')
        self.assertEqual(self.holds.read_text(), holds)

    def test_done_still_refuses_other_statuses(self):
        key = self.new().split()[1]
        self.cli('outcome', 'x-1', key, 'acting', '--evidence', 'working')
        self.cli('outcome', 'x-1', key, 'done', '--evidence', 'confirmed')
        recorded = self.notes.read_text()

        for status in ('seen', 'acting', 'paused'):
            with self.subTest(status=status):
                result = self.cli('outcome', 'x-1', key, status, '--evidence', 'lookup confirmed', fail=True)
                self.assertIn(f'illegal transition done -> {status}', result)
        self.assertEqual(self.notes.read_text(), recorded)

    def test_resume_leaves_replacement_hold(self):
        self.build()
        key = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', key)
        holds = json.loads(self.holds.read_text())
        holds['x-1']['waits_on'] = 'instruction:012345abcdef'
        replacement = json.dumps(holds)
        self.holds.write_text(replacement)
        resume = self.cli('new', 'x-1', '--text', 'resume x-1').split()[1]
        for status in ('acting', 'done'):
            self.cli('outcome', 'x-1', resume, status, '--evidence', 'confirmed')
        self.assertEqual(self.holds.read_text(), replacement)
        self.assertNotIn('docket release', self.calls.read_text())

    def test_no_interrupt_without_attempt_readback(self):
        self.build()
        key = self.new('--stop').split()[1]
        self.env['DROP_NOTE'] = '1'
        self.cli('stop', 'x-1', key, fail=True)
        self.assertNotIn('hc interrupt', self.calls.read_text())
        self.assertIn('recorded', self.cli('status', key))

    def test_stop_refuses_a_different_round_even_at_same_address(self):
        self.build()
        key = self.new('--stop').split()[1]
        with self.loop.open('a') as loop:
            loop.write('- Fix rounds: 2\n')
        self.cli('stop', 'x-1', key, fail=True)
        self.assertIn('paused', self.cli('status', key))
        self.assertNotIn('hc interrupt', self.calls.read_text())
        self.assertNotIn('docket hold', self.calls.read_text())

    def test_uncertain_stop_needs_lookup_not_replay(self):
        self.build()
        key = self.new('--stop').split()[1]
        with self.notes.open('a') as notes:
            notes.write(f'- 2026-01-01 user: [instruction {key} acting] interrupted before receipt\n')
        self.assertIn('paused', self.cli('stop', 'x-1', key))
        self.cli('stop', 'x-1', key)
        self.cli('outcome', 'x-1', key, 'seen', '--evidence', 'guess', fail=True)
        self.assertNotIn('hc interrupt', self.calls.read_text())
        self.cli('outcome', 'x-1', key, 'done', '--evidence', 'lookup idle and held')
        self.assertIn('done', self.cli('status', key))

    def test_ambiguous_then_replaced(self):
        self.build()
        self.env['TWO']='1'
        self.assertIn('clarifying question',self.new('--stop',fail=True))
        self.assertEqual(self.notes.read_text(),'## Notes\n')
        del self.env['TWO']
        key = self.new('--stop').split()[1]
        self.env['TREE']='other'
        self.cli('stop','x-1',key,fail=True)
        self.assertIn('paused',self.cli('status',key))
        self.assertNotIn('hc interrupt',self.calls.read_text())

    def test_closed_ticket_lists_only_unfinished_work(self):
        self.build()
        self.new('--stop')
        self.env['STATUS'] = 'closed'
        self.assertEqual(json.loads(self.cli('pending','--json')),[])
        key = self.new().split()[1]
        waiting = [dict(id=key,ticket='x-1',kind='ordinary')]
        for value in ('seen','acting'):
            self.assertEqual(json.loads(self.cli('pending','--json')),waiting)
            self.cli('outcome','x-1',key,value,'--evidence','checked')
        self.assertEqual(json.loads(self.cli('pending','--json')),waiting)
        self.cli('outcome','x-1',key,'done','--evidence','checked')
        self.assertEqual(json.loads(self.cli('pending','--json')),[])
