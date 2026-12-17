import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('ready-repos.py')


class ReadyReposTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.dev = self.root / 'dev'
        self.dev.mkdir()

    def repo(self, name, tracked=True, worktree=False):
        p = self.dev / name
        p.mkdir(parents=True)
        if worktree:
            (p / '.git').write_text('gitdir: fake\n')
        else:
            (p / '.git').mkdir()
        if tracked:
            (p / 'tickets').mkdir()
        return p

    def run_listing(self):
        cli = self.bin / 'foreman'
        cli.write_text(f'#!{sys.executable}\nimport pathlib,sys\nassert sys.argv[1:]==["ready","--json"]\nprint((pathlib.Path.cwd()/"ready.json").read_text())\n')
        cli.chmod(0o755)
        return subprocess.run([sys.executable, str(SCRIPT), str(self.dev)],
                              env={**os.environ, 'PATH': str(self.bin)}, capture_output=True, text=True)

    def test_files_unchanged_and_legacy_store_untracked(self):
        a = self.repo('a-files')
        ready = [{'id': 'demo-abc', 'title': 'Ready'}]
        (a / 'ready.json').write_text(json.dumps(ready))
        b = self.repo('b-legacy', tracked=False)
        (b / ('.' + 'be' + 'ads')).mkdir()
        r = self.run_listing()
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = json.loads(r.stdout)
        self.assertEqual(rows[0], {'repo': str(a), 'tracker': 'files', 'tickets': ready})
        self.assertEqual(rows[1]['tracker'], 'untracked')
        self.assertIn('owner approval before onboarding in the main checkout', rows[1]['guidance'])
        self.assertEqual(r.stderr, '')

    def test_mixed_repos_select_their_own_cli(self):
        legacy = self.repo('a-legacy')
        (legacy / 'ready.json').write_text('[{"id":"legacy-1"}]')
        current = self.repo('b-current')
        (current / 'docket.toml').write_text('prefix = "current"\n')
        cli = self.bin / 'docket'
        cli.write_text(f'#!{sys.executable}\nimport sys\nassert sys.argv[1:]==["ready","--json"]\n'
                       'print(\'[{"id":"current-1"}]\')\n')
        cli.chmod(0o755)
        result = self.run_listing()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([row['tickets'][0]['id'] for row in json.loads(result.stdout)],
                         ['legacy-1', 'current-1'])

    def test_worktrees_and_dependency_trees_excluded(self):
        self.repo('linked', worktree=True)
        self.repo('node_modules/ignored')
        r = self.run_listing()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [])

    def test_failed_read_keeps_healthy_results(self):
        self.repo('a-broken')
        good = self.repo('z-good')
        (good / 'ready.json').write_text('[]')
        r = self.run_listing()
        self.assertEqual(r.returncode, 1)
        self.assertIn('a-broken', r.stderr)
        self.assertEqual(json.loads(r.stdout), [{'repo': str(good), 'tracker': 'files', 'tickets': []}])
