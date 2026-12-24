import fcntl
import json
import os
import sqlite3
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import test_closeout
import test_launch


SCRIPT = Path(__file__).with_name('worktree_sweep.py')


def sweep_cli(test, repo, env, *options):
    result = subprocess.run([sys.executable, SCRIPT, repo, *options], cwd=repo, env=env,
                            text=True, capture_output=True, timeout=20)
    test.assertEqual(result.returncode, 0, result.stderr + result.stdout)
    return result.stdout


class SweepTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'example repo'
        self.container = self.root / 'example repo-worktrees'
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
                        PATH=f'{self.root}:{os.environ["PATH"]}', HC_LIST='[]',
                        HOME=str(self.root), XDG_CONFIG_HOME=str(self.root / 'config'),
                        PI_CODING_AGENT_SESSION_DIR=str(self.root / 'sessions'))
        self.git('init', '-qb', 'main', self.repo, cwd=self.root)
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'test@example.com')
        (self.repo / 'tracked').write_text('base\n')
        self.git('add', 'tracked')
        self.git('commit', '-qm', 'base')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        self.git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/main')
        hc = self.root / 'hc'
        hc.write_text(f'#!{sys.executable}\n' + '''import json, os, sys
rows = json.loads(os.environ['HC_LIST'])
if sys.argv[1:] == ['ls', '--all', '--json']:
    print(json.dumps({'terminals': [{k: v for k, v in row.items() if k != 'foreground'} for row in rows]}))
elif sys.argv[1] == 'get':
    print(json.dumps(next(row for row in rows if row['address'] == sys.argv[2])))
else:
    sys.exit(2)
''')
        hc.chmod(0o755)
        docket = self.root / 'docket'
        docket.write_text(f'#!{sys.executable}\n' + '''import os, sys
if sys.argv[1:] == ['branch', '--json'] and 'DOCKET_BRANCH' in os.environ:
    print(os.environ['DOCKET_BRANCH'])
else:
    print('error: unknown command', file=sys.stderr)
    sys.exit(2)
''')
        docket.chmod(0o755)

    def git(self, *args, cwd=None):
        return subprocess.check_output(['git', '-C', cwd or self.repo, *args], env=self.env, text=True).strip()

    def tree(self, name, *, legacy=False):
        path = (self.root if legacy else self.container) / name
        self.git('worktree', 'add', '-qb', name.replace(' ', '-'), path)
        return path

    def sweep(self, *options):
        return sweep_cli(self, self.repo, self.env, *options)

    def test_merged_worktree_is_only_removed_on_apply(self):
        tree = self.tree('merged')
        self.assertIn(f'would remove {tree}', self.sweep())
        self.assertTrue(tree.is_dir())
        self.assertIn('merged', self.git('branch', '--list', 'merged'))
        self.assertIn(f'removed {tree}', self.sweep('--apply'))
        self.assertFalse(tree.exists())
        self.assertEqual(self.git('branch', '--list', 'merged'), '')

    def test_keeps_prepared_worktree_until_its_loop_ends(self):
        self.env['HOME'] = str(self.root)
        for label in ('absolute', 'home-relative'):
            with self.subTest(path=label):
                tree = self.tree(label)
                path = tree if label == 'absolute' else Path('~') / tree.relative_to(self.root)
                loop = self.repo / 'builds' / label / 'loop.md'
                loop.parent.mkdir(parents=True)
                prepared = (f'# Loop: {label}\n- Worktree: {path}\n'
                            '- Stage log: {"kind":"stage","from":"select","to":"prepare"}\n')
                loop.write_text(prepared)
                reason = f'kept {tree}: named by an open loop record'
                self.assertIn(reason, self.sweep())
                self.assertIn(reason, self.sweep('--apply'))
                self.assertTrue(tree.is_dir())
                self.assertEqual(self.git('rev-parse', 'HEAD', cwd=tree), self.git('rev-parse', 'HEAD'))

                ended = prepared + '- Stage log: {"kind":"stage","from":"prepare","to":"end"}\n'
                loop.write_text(ended + '- Stage log: {\n')
                self.assertIn(reason, self.sweep())
                loop.write_text(ended)
                self.assertIn(f'would remove {tree}', self.sweep())
                self.assertIn(f'removed {tree}', self.sweep('--apply'))
                self.assertFalse(tree.exists())
                self.assertEqual(self.git('branch', '--list', label), '')

    def test_keeps_unsafe_worktrees_and_their_branches(self):
        dirty = self.tree('dirty')
        (dirty / 'tracked').write_text('edited\n')
        untracked = self.tree('untracked')
        (untracked / 'newfile').touch()
        ignored = self.tree('ignored')
        (self.repo / '.git/info/exclude').write_text('ignored-file\n')
        (ignored / 'ignored-file').touch()
        unpublished = self.tree('unpublished', legacy=True)
        self.git('commit', '-qm', 'local work', '--allow-empty', cwd=unpublished)
        (unpublished / '.pi').mkdir()
        (unpublished / '.pi/session.json').touch()
        live = self.tree('live')
        (live / 'sub').mkdir()
        (live / '.pi').mkdir()
        (live / '.pi/session.json').touch()
        self.env['HC_LIST'] = json.dumps([
            dict(address='t2', state='live', cwd=str(self.repo), foreground={'cwd': str(live / 'sub')}),
        ])
        locked = self.tree('locked')
        self.git('worktree', 'lock', '--reason', 'fixture lock', locked)
        detached = self.container / 'detached'
        self.git('worktree', 'add', '-q', '--detach', detached)
        hidden = self.tree('hidden')
        self.git('update-index', '--assume-unchanged', 'tracked', cwd=hidden)
        (hidden / 'tracked').write_text('not shown in status\n')

        result = self.sweep('--apply', '--move')
        for path, reason in ((self.repo, 'main checkout'), (dirty, 'uncommitted changes'),
                             (untracked, 'untracked or ignored files'), (ignored, 'untracked or ignored files'),
                             (unpublished, 'commits not on any remote branch'),
                             (live, 'live Herdr terminal t2'), (locked, 'locked worktree'),
                             (detached, 'detached HEAD'), (hidden, 'hidden or unmerged index entries')):
            with self.subTest(path=path.name):
                self.assertIn(f'kept {path}: {reason}', result)
                self.assertTrue(path.exists())
        self.assertEqual(self.git('rev-parse', 'refs/heads/unpublished'), self.git('rev-parse', 'HEAD', cwd=unpublished))
        self.assertIn('Summary: remove=0 move=0 keep=9', result)

    def test_preview_groups_entries_behind_untracked_keep(self):
        tree = self.tree('leftovers')
        (self.repo / '.git/info/exclude').write_text('__pycache__/\nnode_modules/\n')
        for name in ('src/__pycache__/a.pyc', 'lib/__pycache__/b.pyc', '.pi/session.json',
                     'node_modules/pkg/index.js', 'scratch/notes.txt', 'scratch/data.txt', 'draft\nname'):
            path = tree / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

        self.assertIn(
            f'kept {tree}: untracked or ignored files\n'
            "  '**/__pycache__/': 2\n"
            "  '.pi/': 1\n"
            "  'draft\\nname': 1\n"
            "  'node_modules/': 1\n"
            "  'scratch/': 2\n",
            self.sweep(),
        )
        self.assertTrue(tree.is_dir())

    def test_disposable_entries_do_not_keep_merged_worktrees(self):
        self.git('remote', 'add', 'origin', 'git@github.com:rpmessner/docket.git')
        (self.repo / 'Cargo.toml').touch()
        self.git('add', 'Cargo.toml')
        self.git('commit', '-qm', 'Cargo manifest')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        (self.repo / '.git/info/exclude').write_text('/target/\n__pycache__/\n')
        cases = (('python', 'src/__pycache__/a.pyc', '**/__pycache__/'),
                 ('runtime', '.pi/session.json', '.pi/'),
                 ('cargo', 'target/debug/output', 'target/'))
        trees = []
        for name, entry, group in cases:
            tree = self.tree(name)
            path = tree / entry
            path.parent.mkdir(parents=True)
            path.touch()
            trees.append((tree, path, group))

        preview = self.sweep()
        for tree, path, group in trees:
            with self.subTest(tree=tree.name, mode='preview'):
                self.assertIn(f'would remove {tree}: merged into the remote base\n  {group!r}: 1', preview)
                self.assertTrue(path.exists())
        result = self.sweep('--apply')
        for tree, _, _ in trees:
            with self.subTest(tree=tree.name, mode='apply'):
                self.assertIn(f'removed {tree}: merged into the remote base', result)
                self.assertFalse(tree.exists())

    def test_unexpected_entries_still_keep_worktrees(self):
        (self.repo / '.git/info/exclude').write_text('__pycache__/\n')
        external = self.root / 'external'
        external.mkdir()
        sentinel = external / 'saved.pyc'
        sentinel.write_text('keep me')
        entries = {}
        for name, entry in (('mixed', 'draft'), ('nested-pi', 'src/.pi/session.json'),
                            ('cache-draft', '__pycache__/notes.txt')):
            path = self.tree(name) / entry
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
            entries[name] = path
        draft = entries['mixed']
        (draft.parent / '.pi').mkdir()
        (draft.parent / '.pi/session.json').touch()

        linked_pi = self.tree('symlink-pi') / '.pi'
        linked_pi.symlink_to(external, target_is_directory=True)
        entries['symlink-pi'] = linked_pi
        linked_bytecode = self.tree('symlink-bytecode') / '__pycache__/link.pyc'
        linked_bytecode.parent.mkdir()
        linked_bytecode.symlink_to(sentinel)
        entries['symlink-bytecode'] = linked_bytecode
        nested = self.tree('nested-repo') / '__pycache__/embedded'
        nested.mkdir(parents=True)
        self.git('init', '-qb', 'main', cwd=nested)
        (nested / 'draft.pyc').touch()
        entries['nested-repo'] = nested / 'draft.pyc'

        tracked = self.tree('tracked-pi')
        (tracked / '.pi').mkdir()
        (tracked / '.pi/saved.txt').touch()
        self.git('add', '.pi/saved.txt', cwd=tracked)
        self.git('commit', '-qm', 'keep Pi file in Git', cwd=tracked)
        self.git('update-ref', 'refs/remotes/origin/main', self.git('rev-parse', 'HEAD', cwd=tracked))
        (tracked / '.pi/session.json').touch()
        entries['tracked-pi'] = tracked / '.pi/session.json'

        result = self.sweep('--apply')
        for name, path in entries.items():
            with self.subTest(tree=name):
                self.assertIn(f'kept {self.container / name}: untracked or ignored files', result)
                self.assertTrue(path.exists())
        self.assertTrue((draft.parent / '.pi/session.json').exists())
        self.assertEqual(sentinel.read_text(), 'keep me')

    def test_target_requires_ignored_root_cargo_output_from_docket(self):
        self.git('remote', 'add', 'origin', 'https://github.com/rpmessner/docket')
        exclude = self.repo / '.git/info/exclude'
        exclude.write_text('/target/\n')
        no_manifest = self.tree('no-manifest')
        (no_manifest / 'target').mkdir()
        (no_manifest / 'target/output').touch()
        self.assertIn(f'kept {no_manifest}: untracked or ignored files', self.sweep('--apply'))
        self.assertTrue((no_manifest / 'target/output').exists())

        (self.repo / 'Cargo.toml').touch()
        self.git('add', 'Cargo.toml')
        self.git('commit', '-qm', 'Cargo manifest')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        cargo = self.tree('cargo')
        (cargo / 'target').mkdir()
        (cargo / 'target/output').touch()
        exclude.write_text('')
        self.assertIn(f'kept {cargo}: untracked or ignored files', self.sweep('--apply'))
        self.assertTrue((cargo / 'target/output').exists())

        exclude.write_text('target/\n')
        nested = self.tree('nested-target')
        (nested / 'src/target').mkdir(parents=True)
        (nested / 'src/target/output').touch()
        self.assertIn(f'kept {nested}: untracked or ignored files', self.sweep())
        self.assertTrue((nested / 'src/target/output').exists())

        self.git('remote', 'set-url', 'origin', 'https://github.com/other/docket.git')
        self.assertIn(f'kept {cargo}: untracked or ignored files', self.sweep('--apply'))
        self.assertTrue((cargo / 'target/output').exists())

    def test_migration_preserves_disposable_files(self):
        tree = self.tree('legacy-with-runtime', legacy=True)
        self.git('commit', '-qm', 'published work', '--allow-empty', cwd=tree)
        self.git('update-ref', 'refs/remotes/origin/legacy-with-runtime', self.git('rev-parse', 'HEAD', cwd=tree))
        (tree / '.pi').mkdir()
        (tree / '.pi/session.json').write_text('runtime')
        target = self.container / tree.name
        self.assertIn(f'moved {tree} -> {target}', self.sweep('--apply', '--move'))
        self.assertEqual((target / '.pi/session.json').read_text(), 'runtime')

    def test_move_requires_apply_and_rewrites_the_recorded_sibling(self):
        legacy = self.tree('legacy build', legacy=True)
        recorded = self.tree('recorded', legacy=True)
        for tree in (legacy, recorded):
            self.git('commit', '-qm', 'published work', '--allow-empty', cwd=tree)
            self.git('update-ref', 'refs/remotes/origin/' + tree.name.replace(' ', '-'), self.git('rev-parse', 'HEAD', cwd=tree))
        loop = self.repo / 'builds/fixture-1/loop.md'
        loop.parent.mkdir(parents=True)
        loop.write_text(f'- Worktree: {recorded}\n')

        preview = self.sweep()
        target = self.container / legacy.name
        self.assertIn(f'would move {legacy} -> {target}', preview)
        self.assertIn(f'kept {recorded}: named by an open loop record', preview)
        self.assertIn('Summary: remove=0 move=1 keep=2', preview)
        for options in (('--move',), ('--apply',)):
            self.sweep(*options)
            self.assertTrue(legacy.is_dir())
            self.assertFalse(target.exists())
        self.assertIn(f'moved {legacy} -> {target}', self.sweep('--move', '--apply'))
        self.assertTrue(target.is_dir())
        self.assertFalse(legacy.exists())
        self.assertFalse(recorded.exists())
        moved = self.container / recorded.name
        self.assertIn(f'worktree {moved}', self.git('worktree', 'list', '--porcelain'))
        self.assertEqual(loop.read_text(), f'- Worktree: {moved}\n- Moved from: {recorded}\n')
        self.assertEqual(self.git('branch', '--show-current', cwd=target), 'legacy-build')

    def test_move_previews_rewrites_for_an_open_loop(self):
        tree = self.tree('open-build', legacy=True)
        self.git('commit', '-qm', 'published work', '--allow-empty', cwd=tree)
        self.git('update-ref', 'refs/remotes/origin/open-build', self.git('rev-parse', 'HEAD', cwd=tree))
        loop = self.repo / 'builds/open-build/loop.md'
        loop.parent.mkdir(parents=True)
        original = f'- Worktree: {tree}\n- Stage log: {{"kind":"stage","to":"prepare"}}\n'
        loop.write_text(original)

        preview = self.sweep('--move')
        self.assertIn(f'would move {tree} -> {self.container / tree.name}', preview)
        self.assertIn(f'would rewrite {loop}', preview)
        self.assertEqual(loop.read_text(), original)
        self.assertTrue(tree.is_dir())

    def test_prunes_missing_registration_without_deleting_its_branch(self):
        tree = self.tree('missing')
        # Simulate an already-missing directory rather than using Git to unregister it.
        tree.rename(self.root / 'old-backup')
        loop = self.repo / 'builds/missing/loop.md'
        loop.parent.mkdir(parents=True)
        loop.write_text(f'- Worktree: {tree}\n- Stage log: {{"kind":"stage","to":"prepare"}}\n')
        self.assertIn(f'kept {tree}: named by an open loop record', self.sweep('--apply'))
        with loop.open('a') as record:
            record.write('- Stage log: {"kind":"stage","to":"end"}\n')
        self.assertIn(f'would remove {tree}: missing worktree', self.sweep())
        self.assertIn(str(tree), self.git('worktree', 'list', '--porcelain'))
        self.assertIn(f'removed {tree}: missing worktree', self.sweep('--apply'))
        self.assertNotIn(str(tree), self.git('worktree', 'list', '--porcelain'))
        self.assertIn('missing', self.git('branch', '--list', 'missing'))

    def test_sweeps_linked_code_against_its_configured_work_branch(self):
        tree = self.tree('work-only')
        self.git('commit', '-qm', 'landed on work', '--allow-empty', cwd=tree)
        self.git('update-ref', 'refs/remotes/origin/work', self.git('rev-parse', 'HEAD', cwd=tree))
        code = self.repo
        tickets = self.root / 'tickets'
        self.git('init', '-qb', 'main', tickets, cwd=self.root)
        (tickets / 'docket.toml').touch()
        self.env['DOCKET_BRANCH'] = json.dumps(dict(default_branch='main', work_branch='work', code_repo=str(code)))
        recorded = self.tree('recorded', legacy=True)
        self.git('commit', '-qm', 'not landed', '--allow-empty', cwd=recorded)
        self.git('update-ref', 'refs/remotes/origin/recorded', self.git('rev-parse', 'HEAD', cwd=recorded))
        loop = tickets / 'builds/fixture-1/loop.md'
        loop.parent.mkdir(parents=True)
        loop.write_text(f'- Worktree: {recorded}\n')

        self.repo = tickets
        result = self.sweep('--apply', '--move')
        self.assertIn(f'removed {tree}', result)
        moved = self.container / recorded.name
        self.assertIn(f'moved {recorded} -> {moved}', result)
        self.assertFalse(tree.exists())
        self.assertTrue(moved.exists())
        self.assertIn(f'- Worktree: {moved}\n', loop.read_text())

    def test_external_record_is_previewed_but_not_rewritten(self):
        tree = self.tree('external', legacy=True)
        self.git('commit', '-qm', 'published work', '--allow-empty', cwd=tree)
        self.git('update-ref', 'refs/remotes/origin/external', self.git('rev-parse', 'HEAD', cwd=tree))
        tickets = self.root / 'tickets'
        loop = tickets / 'builds/fixture-1/loop.md'
        loop.parent.mkdir(parents=True)
        original = f'- Worktree: {tree}\n'
        loop.write_text(original)
        config = Path(self.env['XDG_CONFIG_HOME']) / 'docket/config.toml'
        config.parent.mkdir(parents=True)
        config.write_text(f'repos = [{json.dumps(str(tickets))}]\n')

        preview = self.sweep('--move')
        self.assertIn(f'would move {tree}', preview)
        self.assertIn(f'would rewrite {loop} (read-only checkout)', preview)
        result = self.sweep('--apply', '--move')
        self.assertIn(f'kept {tree}: record outside the supplied checkout: {loop}', result)
        self.assertTrue(tree.is_dir())
        self.assertEqual(loop.read_text(), original)

    def test_recorded_move_refuses_a_live_foreground_or_locked_loop(self):
        tree = self.tree('busy', legacy=True)
        loop = self.repo / 'builds/busy/loop.md'
        loop.parent.mkdir(parents=True)
        original = f'- Worktree: {tree}\n'
        loop.write_text(original)
        self.env['HC_LIST'] = json.dumps([
            dict(address='t2', state='live', cwd=str(self.repo), foreground={'cwd': str(tree / 'sub')}),
        ])
        self.assertIn(f'kept {tree}: live Herdr terminal t2', self.sweep('--apply', '--move'))
        self.env['HC_LIST'] = '[]'
        with loop.open('r+') as record:
            fcntl.flock(record, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertIn(f'kept {tree}: loop record is locked', self.sweep('--apply', '--move'))
        self.assertEqual(loop.read_text(), original)
        self.assertTrue(tree.is_dir())
        self.assertFalse((self.container / tree.name).exists())

    def test_keeps_recorded_worktree_with_an_agy_conversation(self):
        tree = self.tree('agy-build', legacy=True)
        loop = self.repo / 'builds/agy-build/loop.md'
        loop.parent.mkdir(parents=True)
        loop.write_text(f'- Worktree: {tree}\n- Harness: agy\n')
        db = self.root / '.gemini/antigravity-cli/conversation_summaries.db'
        db.parent.mkdir(parents=True)
        with sqlite3.connect(str(db)) as conn:
            conn.execute('CREATE TABLE conversation_summaries (workspace_uris TEXT, parent_conversation_id TEXT)')
            conn.execute('INSERT INTO conversation_summaries VALUES (?, ?)', (json.dumps([tree.as_uri()]), ''))
        conn.close()

        for options in (('--move',), ('--apply', '--move')):
            self.assertIn(f'kept {tree}: stored Agy conversation', self.sweep(*options))
            self.assertTrue(tree.is_dir())

    def test_failed_terminal_listing_keeps_merged_worktree(self):
        tree = self.tree('merged')
        self.env['HC_LIST'] = 'invalid JSON'
        self.assertIn(f'kept {tree}: cannot verify Herdr terminals', self.sweep('--apply'))
        self.assertTrue(tree.exists())


class MovedBuildTest(unittest.TestCase):
    def fixture(self, klass):
        fixture = klass()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        return fixture

    def test_resume_and_restart_use_the_moved_build(self):
        f = self.fixture(test_launch.LaunchTest)
        f.tree = f.root / 'legacy:demo-1'
        moved = f.root / 'ticket repo-worktrees' / f.tree.name
        f.failed_start(('--model', 'first/model', '--worktree', f.tree))
        with f.brief.open('a') as brief:
            print(f'Run from {f.tree}. Read `{f.tree}/notes`, not `{f.tree}-backup`.', file=brief)
        f.git('update-ref', 'refs/remotes/origin/main', f.git('rev-parse', 'HEAD'))
        f.git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/main')
        f.env.update(DOCKET_LOOP='1', PI_CODING_AGENT_SESSION_DIR=str(f.root / 'sessions'))
        docket = f.root / 'docket'
        docket.write_text(docket.read_text().replace("if os.getenv('CHECK_LOCK')", """if args == ['guard', 'paths', '--json']:
    print('error: unknown command', file=sys.stderr)
    sys.exit(2)
if os.getenv('CHECK_LOCK')""", 1))
        old_terminal = dict(address='t9', state='finished', name='demo-1-build', cwd=str(f.tree),
                            labels={'ticket': 'demo-1'})
        f.env['TERMINALS'] = json.dumps([old_terminal])
        session_id = 'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee'
        base = Path(f.env['PI_CODING_AGENT_SESSION_DIR'])
        parent_folder = f'--{str(f.root).lstrip("/").replace("/", "-")}'
        old_session = base / (parent_folder + '-legacy-demo-1--') / f'fixture_{session_id}.jsonl'
        old_session.parent.mkdir(parents=True)
        parent_session = old_session.with_name('parent_old-session.jsonl')
        parent_session.write_text(json.dumps(dict(type='session', id='old-session', cwd=str(f.tree))) + '\n')
        header = dict(type='session', id=session_id, cwd=str(f.tree), parentSession=str(parent_session))
        message = '{"type":"message","id":"original"}\n'
        old_session.write_text(json.dumps(header) + '\n' + message)
        before = old_session.stat().st_mtime_ns
        new_session = base / (parent_folder + '-ticket repo-worktrees-legacy-demo-1--') / old_session.name

        preview = sweep_cli(self, f.repo, f.env, '--move')
        self.assertIn(f'would rewrite {old_session} -> {new_session}', preview)
        self.assertIn(f'would rewrite {f.brief}', preview)
        sweep_cli(self, f.repo, f.env, '--apply', '--move')
        self.assertFalse(old_session.exists())
        self.assertEqual(new_session.stat().st_mtime_ns, before)
        new_header, body = new_session.read_text().split('\n', 1)
        new_parent = new_session.with_name(parent_session.name)
        self.assertFalse(parent_session.exists())
        self.assertEqual(json.loads(new_parent.read_text())['cwd'], str(moved))
        self.assertEqual(json.loads(new_header), dict(header, cwd=str(moved), parentSession=str(new_parent)))
        self.assertEqual(body, message)
        brief = f.brief.read_text()
        self.assertIn(f'- Worktree: {moved} on ', brief)
        self.assertIn(f'Run from {moved}. Read `{moved}/notes`, not `{f.tree}-backup`.', brief)

        f.env['GET'] = '{"state":"live","status":{"app":"pi","state":"idle"},"turn":0}'
        self.assertEqual(f.cli('resume', 'demo-1'), 't10')
        run, = [args for args in f.calls if args[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(moved))
        self.assertEqual(run[run.index('--session') + 1], session_id)

        f.log.write_text('')
        del f.env['GET']
        resumed = dict(old_terminal, address='t10', cwd=str(moved))
        f.env.update(ADDRESS='t11', DETAILS=json.dumps({'t9': old_terminal, 't11':
                     dict(state='live', status={'state': 'working'}, turn=0)}),
                     TERMINALS=json.dumps([old_terminal, resumed]))
        self.assertEqual(f.cli('restart', 'demo-1', '--model', 'second/model'), 't11')
        run, = [args for args in f.calls if args[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(moved))

    def test_retire_accepts_the_finished_terminal_at_its_exact_old_cwd(self):
        f = self.fixture(test_closeout.CloseoutTest)
        f.build_without_pr()
        f.terminals[0]['state'] = 'finished'
        scratch = dict(address='t4', name='test', state='finished', cwd=str(f.tree / 'sub'),
                       labels={'ticket': 'x-1', 'scratch': '1'})
        unrelated = dict(f.terminals[0], address='t3', cwd=str(f.tree / 'sub'))
        f.terms.write_text(json.dumps([*f.terminals, unrelated, scratch]))
        f.env['PI_CODING_AGENT_SESSION_DIR'] = str(f.root / 'sessions')
        moved = f.root / 'demo-worktrees' / f.tree.name
        self.assertIn(f'moved {f.tree} -> {moved}', sweep_cli(self, f.repo, f.env, '--apply', '--move'))
        self.assertTrue(moved.is_dir())
        f.terminals[0]['state'] = 'live'
        f.terms.write_text(json.dumps([*f.terminals, unrelated, scratch]))
        self.assertIn('cannot verify ownership of t1', f.cli(*test_closeout.RETIRE, code=2))
        self.assertTrue(moved.is_dir())
        f.terminals[0]['state'] = 'finished'
        f.terms.write_text(json.dumps([*f.terminals, unrelated, scratch]))
        self.assertIn('remove_terminals t1: ok removed t2 t1', f.cli(*test_closeout.RETIRE))
        self.assertFalse(moved.exists())
        self.assertEqual(json.loads(f.terms.read_text()), [unrelated])
