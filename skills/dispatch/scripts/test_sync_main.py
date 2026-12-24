import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('sync-main.py')


class SyncMainTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.origin = root / 'origin'
        self.repo = root / 'checkout'
        self.env = dict(os.environ, HOME=str(root), PATH=f'{root}:{os.environ["PATH"]}',
                        GIT_CONFIG_NOSYSTEM='1')
        for name in ('hc', 'docket', 'gh'):
            stub = root / name
            stub.write_text('#!/bin/sh\nexit 99\n')
            stub.chmod(0o755)
        (root/'docket').write_text('''#!/bin/sh
if [ "$*" != 'branch --json' ]; then exit 99; fi
if [ -n "$FAIL_BRANCH" ]; then echo "$FAIL_BRANCH" >&2; exit 2; fi
if [ -n "$BRANCHES" ]; then echo "$BRANCHES"; exit; fi
echo "error: unknown command 'branch'. Did you mean 'docket graph'?" >&2
exit 2
''')
        self.git(root, 'init', '-qb', 'main', self.origin)
        self.git(self.origin, 'config', 'user.name', 'test')
        self.git(self.origin, 'config', 'user.email', 'test@example.org')
        self.publish({'questions/q': 'open', '.claude/settings.json': '{}', 'code': 'old'})
        self.git(root, 'clone', '-q', self.origin, self.repo)

    def git(self, repo, *args):
        return subprocess.check_output(['git', *args], cwd=repo, env=self.env, text=True).strip()

    def publish(self, changes):
        for name, value in changes.items():
            path = self.origin / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value)
        self.git(self.origin, 'add', '.')
        self.git(self.origin, 'commit', '-qm', 'change')

    def sync(self, *args, code=0, target=None):
        result = subprocess.run([sys.executable, SCRIPT, self.repo, *args], env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        if not code and '--dry-run' not in args:
            self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'),
                             target or self.git(self.origin, 'rev-parse', 'HEAD'))
        return result.stdout + result.stderr

    def snapshot(self):
        files = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob('*')
                 if '.git' not in p.parts and p.is_file()}
        return self.git(self.repo, 'rev-parse', 'HEAD'), self.git(self.repo, 'ls-files', '-s'), files

    def refused(self, reason):
        before = self.snapshot()
        self.assertIn(reason, self.sync(code=2))
        self.assertEqual(self.snapshot(), before)

    def test_only_home_prefix_differences_drop(self):
        self.publish({'tickets/t.md': 'open', 'builds/t/report.md': 'draft'})
        self.sync()
        ticket = self.repo/'tickets/t.md'
        report = self.repo/'builds/t/report.md'
        ticket.write_text(f'closed at {self.repo}')
        report.write_text(f'{self.repo} plus local notes')
        self.publish({'tickets/t.md': 'closed at ~/checkout', 'builds/t/report.md': '~/checkout'})
        self.assertIn('dropped tickets/t.md', self.sync('--dry-run'))
        self.assertIn(str(self.repo), ticket.read_text())
        self.assertIn('kept builds/t/report.md', self.sync())
        self.assertEqual(ticket.read_text(), 'closed at ~/checkout')
        self.assertEqual(report.read_text(), f'{self.repo} plus local notes')

    def test_linked_code_paths_are_not_coordinator_records(self):
        tickets = self.repo.parent/'tickets'
        self.git(self.repo, 'init', '-qb', 'main', tickets)
        self.env['BRANCHES'] = ('{"work_branch":"main","default_branch":"main",'
                                f'"code_repo":"{self.repo}"}}')
        (self.repo/'questions/q').write_text('local code')
        self.publish({'questions/q': 'incoming code'})
        result = subprocess.run([sys.executable, SCRIPT, tickets], env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn('local change blocks update', result.stderr)
        self.assertEqual((self.repo/'questions/q').read_text(), 'local code')

    def test_linked_checkout(self):
        tickets = self.repo.parent/'tickets'
        self.git(self.repo, 'init', '-qb', 'main', tickets)
        self.publish({'code': 'new'})
        for path in ('../checkout', str(self.repo/'questions'), str(self.repo)):
            self.env['BRANCHES'] = ('{"work_branch":"main","default_branch":"main",'
                                    f'"code_repo":"{path}"}}')
            result = subprocess.run([sys.executable, SCRIPT, tickets], env=self.env,
                                    capture_output=True, text=True)
            if path != str(self.repo):
                self.assertEqual(result.returncode, 2)
                self.assertIn('code_repo', result.stderr)
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.repo/'code').read_text(), 'new')
        self.assertFalse((tickets/'code').exists())

    def test_work_branch_needs_work_checkout(self):
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'
        self.git(self.origin, 'switch', '-qc', 'work')
        self.publish({'questions/q': 'answered', 'code': 'new'})
        self.git(self.origin, 'switch', '-q', 'main')
        self.refused('expected work branch work')
        self.git(self.repo, 'switch', '-q', '-c', 'feature')
        self.refused('expected work branch work')

    def test_work_branch_fast_forwards_checkout(self):
        # Default production, work staging: the main checkout follows staging.
        self.git(self.origin, 'branch', 'production')
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.origin, 'switch', '-qc', 'staging')
        self.publish({'questions/q': 'answered', 'code': 'new'})
        target = self.git(self.origin, 'rev-parse', 'HEAD')
        self.git(self.origin, 'symbolic-ref', 'HEAD', 'refs/heads/production')
        self.env['BRANCHES'] = '{"work_branch":"staging","default_branch":"production"}'
        self.git(self.repo, 'switch', '-q', '-c', 'staging', base)
        (self.repo/'questions/q').write_text('answered')
        output = self.sync(target=target)
        self.assertIn('dropped questions/q', output)
        self.assertEqual(self.git(self.repo, 'branch', '--show-current'), 'staging')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'origin/staging'), target)
        self.assertEqual((self.repo/'code').read_text(), 'new')
        self.assertEqual(self.git(self.repo, 'status', '--porcelain'), '')

    def test_work_branch_refuses_default_checkout(self):
        self.git(self.origin, 'branch', 'production')
        self.git(self.origin, 'switch', '-qc', 'staging')
        self.publish({'code': 'new'})
        self.git(self.origin, 'symbolic-ref', 'HEAD', 'refs/heads/production')
        self.env['BRANCHES'] = '{"work_branch":"staging","default_branch":"production"}'
        self.git(self.repo, 'switch', '-q', 'main')
        self.refused('expected work branch staging; main checkout is on main')
        self.git(self.repo, 'switch', '-q', '--detach')
        self.refused('expected work branch staging; main checkout is on a detached HEAD')

    def test_default_work_branch_keeps_default_checkout(self):
        self.env['BRANCHES'] = '{"work_branch":"main","default_branch":"main"}'
        self.git(self.repo, 'switch', '-qc', 'feature')
        self.refused('expected default branch main')

    def test_branch_read(self):
        self.publish({'code': 'changed'})
        self.env['FAIL_BRANCH'] = 'Cannot read branch setting.'
        self.refused('Cannot read branch setting.')
        del self.env['FAIL_BRANCH']
        for raw in ('bad', '[]', '{}', '{"work_branch":"main"}',
                    '{"work_branch":"work","work_branch":"main","default_branch":"main"}',
                    '{"work_branch":1,"default_branch":"main"}',
                    '{"work_branch":"main","default_branch":" "}'):
            self.env['BRANCHES'] = raw
            self.refused('docket branch --json')
        self.env['BRANCHES'] = '{"work_branch":"main","default_branch":"main"}'
        self.assertIn('synced', self.sync())

    def test_failure_after_fast_forward_rolls_back_index_files_and_head(self):
        self.publish({'tickets/t': 'closed', 'questions/q': 'pending', 'code': 'new', 'added': 'new'})
        (self.repo / 'tickets').mkdir()
        (self.repo / 'tickets/t').write_text('closed')
        (self.repo / 'questions/q').write_text('answered')
        (self.repo / '.claude/settings.json').write_text('private')
        self.git(self.repo, 'add', '.claude/settings.json')
        before = self.snapshot()
        record = self.repo / 'questions/q'
        link = self.repo.parent / 'original'
        os.link(record, link)
        stub = self.repo.parent / 'git'
        stub.write_text(f'''#!/bin/sh
if [ "$1" = merge ]; then
    {shutil.which('git')} "$@" || exit 98
    echo injected >&2
    exit 99
fi
exec {shutil.which('git')} "$@"
''')
        stub.chmod(0o755)
        self.assertIn('injected', self.sync(code=1))
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(record.samefile(link))

    def test_late_answer_blocks_merge_but_is_not_deleted_by_rollback(self):
        self.publish({'questions/late': 'open', 'questions/q': 'pending'})
        (self.repo / 'questions/q').write_text('answered')
        stub = self.repo.parent / 'git'
        stub.write_text(f'''#!/bin/sh
if [ "$1" = merge ]; then
    echo answered > questions/late
fi
exec {shutil.which('git')} "$@"
''')
        stub.chmod(0o755)
        before = self.snapshot()
        self.sync(code=1)
        before[2][Path('questions/late')] = 'answered\n'.encode()
        self.assertEqual(self.snapshot(), before)

    def test_dry_run_sees_remote_without_updating_checkout(self):
        self.publish({'questions/q': 'pending'})
        (self.repo / 'questions/q').write_text('answered')
        before = self.snapshot(), self.git(self.repo, 'show-ref')
        out = self.sync('--dry-run')
        self.assertIn('kept questions/q', out)
        self.assertIn('would sync', out)
        self.assertEqual((self.snapshot(), self.git(self.repo, 'show-ref')), before)
        self.assertFalse((self.repo / '.git/FETCH_HEAD').exists())

    def test_step_records_after_merge(self):
        self.publish({'steps/a.json': 'open', 'steps/b.json': 'open'})
        steps = self.repo / 'steps'
        steps.mkdir()
        (steps / 'a.json').write_text('open')
        (steps / 'b.json').write_text('done')
        (steps / 'c.json').write_text('open')
        output = self.sync()
        self.assertIn('dropped steps/a.json', output)
        self.assertIn('kept steps/b.json', output)
        self.assertIn('kept steps/c.json', output)
        self.assertEqual(self.git(self.repo, 'diff', '--name-only'), 'steps/b.json')
        self.assertEqual((steps / 'b.json').read_text(), 'done')

    def test_noncolliding_records_are_reported(self):
        self.publish({'code': 'new'})
        (self.repo / 'questions/q').write_text('answered')
        (self.repo / 'builds/t').mkdir(parents=True)
        (self.repo / 'builds/t/report.md').write_text('local')
        output = self.sync()
        self.assertIn('kept questions/q', output)
        self.assertIn('kept builds/t/report.md', output)

    def test_hidden_edit_cannot_be_overwritten(self):
        self.publish({'questions/q': 'pending'})
        self.git(self.repo, 'update-index', '--assume-unchanged', 'questions/q')
        (self.repo / 'questions/q').write_text('answered')
        self.refused('questions/q')

    def test_unmanaged_collision(self):
        self.publish({'questions/q': 'pending', 'code': 'new'})
        (self.repo / 'questions/q').write_text('answered')
        (self.repo / 'code').write_text('mine')
        self.refused('code')

    def test_local_records_excludes_gate_logs_but_keeps_report(self):
        build = Path('builds/t')
        (self.repo/build).mkdir(parents=True)
        (self.repo/build/'gate-fail-12.log').write_text('local diagnostics')
        (self.repo/build/'report.md').write_text('tested')
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.repo)
        files, _ = runpy.run_path(str(SCRIPT))['local_records']()
        self.assertEqual(files, [build/'report.md'])

    def test_evidence_is_not_managed(self):
        name = 'builds/t/evidence/file'
        self.publish({name: 'merged'})
        (self.repo / name).parent.mkdir(parents=True)
        (self.repo / name).write_text('local')
        self.refused(name)

    def test_rename(self):
        self.git(self.origin, 'mv', 'questions/q', 'questions/new')
        self.publish({})
        (self.repo / 'questions/q').write_text('answered')
        self.refused('questions/q')

    def test_wrong_branch(self):
        self.git(self.repo, 'switch', '-qc', 'feature')
        self.refused('main')

    def test_merge_in_progress(self):
        (self.repo / '.git/MERGE_HEAD').write_text(self.git(self.repo, 'rev-parse', 'HEAD'))
        self.refused('merge')

    def test_already_level(self):
        self.assertIn('already level', self.sync())

    def test_answer_survives_with_unrelated_settings(self):
        self.publish({'questions/q': 'pending', 'code': 'new'})
        (self.repo / 'questions/q').write_text('answered')
        (self.repo / '.claude/settings.json').write_text('private')
        self.assertIn('kept questions/q', self.sync())
        self.assertEqual((self.repo / 'questions/q').read_text(), 'answered')
        self.assertEqual((self.repo / '.claude/settings.json').read_text(), 'private')
        self.assertEqual((self.repo / 'code').read_text(), 'new')
        self.assertEqual(self.git(self.repo, 'diff', '--cached'), '')

    def test_identical_untracked_record(self):
        self.publish({'tickets/t': 'closed'})
        (self.repo / 'tickets').mkdir()
        (self.repo / 'tickets/t').write_text('closed')
        self.git(self.repo, 'fetch', '-q', 'origin')
        blocked = subprocess.run(['git', 'merge', '--ff-only', 'origin/main'], cwd=self.repo,
                                 env=self.env, capture_output=True, text=True)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn('tickets/t', blocked.stderr)
        self.assertIn('dropped tickets/t', self.sync())
        self.assertEqual(self.git(self.repo, 'status', '--porcelain'), '')

    def test_work_branch_checkout_syncs_work_branch(self):
        self.make_production_and_staging()
        self.git(self.repo, 'switch', '-q', 'staging')
        local_prod = self.git(self.repo, 'rev-parse', 'production')
        origin_prod = self.git(self.origin, 'rev-parse', 'production')
        self.git(self.origin, 'switch', '-q', 'staging')
        self.publish({'code': 'staging-v2', 'questions/q': 'answered'})
        target = self.git(self.origin, 'rev-parse', 'staging')
        self.git(self.origin, 'switch', '-q', 'production')
        (self.repo / 'questions/q').write_text('local-answer')
        before = self.snapshot()
        dry = self.run_sync_raw('--dry-run')
        self.assertIn('would sync', dry)
        self.assertEqual(self.snapshot(), before)
        out = self.run_sync_raw()
        self.assertIn('synced ' + target, out)
        self.assertIn('kept questions/q', out)
        self.assertEqual(self.git(self.repo, 'branch', '--show-current'), 'staging')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), target)
        self.assertEqual((self.repo / 'code').read_text(), 'staging-v2')
        self.assertEqual((self.repo / 'questions/q').read_text(), 'local-answer')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'production'), local_prod)
        self.assertEqual(self.git(self.origin, 'rev-parse', 'production'), origin_prod)

    def test_no_separate_work_branch_unchanged(self):
        self.make_production_and_staging()
        self.env['BRANCHES'] = '{"default_branch":"production","work_branch":"production"}'
        self.git(self.origin, 'switch', '-q', 'production')
        self.publish({'code': 'prod-v2'})
        target = self.git(self.origin, 'rev-parse', 'production')
        out = self.run_sync_raw()
        self.assertIn('synced ' + target, out)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), target)
        self.git(self.repo, 'switch', '-q', 'staging')
        self.refused('expected default branch production')

    def make_production_and_staging(self):
        """Set up a repo with default branch 'production' and work branch 'staging'."""
        self.git(self.origin, 'branch', '-m', 'main', 'production')
        self.git(self.origin, 'symbolic-ref', 'HEAD', 'refs/heads/production')
        self.git(self.origin, 'switch', '-qc', 'staging')
        self.publish({'code': 'staging-v1'})
        self.git(self.origin, 'switch', '-q', 'production')
        shutil.rmtree(self.repo)
        self.git(self.repo.parent, 'clone', '-q', self.origin, self.repo)
        self.env['BRANCHES'] = '{"default_branch":"production","work_branch":"staging"}'

    def run_sync_raw(self, *args, code=0):
        result = subprocess.run([sys.executable, SCRIPT, self.repo, *args], env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr
