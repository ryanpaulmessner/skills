import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

import repo_factory

SCRIPT = Path(__file__).resolve().with_name('repo_factory.py')
ROOT = Path(__file__).resolve().parents[3]

VALID = textwrap.dedent('''\
    source: rpmessner/skills
    path: factory
    workers:
      include:
        - coordinator
        - builder
    x-house:
      repo:
        owner: rpmessner
        name: demo
      differences:
        - stage: review
          note: Run the Mac check on work_mac.
        - stage: build
          note: "Gate: scripts/gate.sh"
''')


class RepoFactoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.factory = self.root / 'factory'
        shutil.copytree(ROOT / 'factory', self.factory)
        patcher = patch.dict(os.environ, DISPATCH_FACTORY_DIR=str(self.factory))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.checkout = self.root / 'demo'
        self.git('init', '-q', '-b', 'main', str(self.checkout), cwd=self.root)
        self.git('remote', 'add', 'origin', 'git@github.com:rpmessner/demo.git')
        self.file = self.checkout / '.factory/imports/house.yaml'

    def git(self, *args, cwd=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        subprocess.run(['git', *args], cwd=cwd or self.checkout, check=True, env=env, capture_output=True)

    def write(self, text):
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.file.write_text(text)

    def refused(self, text, *expected):
        self.write(text)
        with self.assertRaises(ValueError) as caught:
            repo_factory.load(self.checkout)
        message = str(caught.exception)
        self.assertIn(str(self.file), message)
        for part in expected:
            self.assertIn(part, message)
        return message

    def cli(self, *args):
        env = dict(os.environ, DISPATCH_FACTORY_DIR=str(self.factory))
        return subprocess.run([sys.executable, '-I', str(SCRIPT), *args], cwd=self.checkout,
                              capture_output=True, text=True, env=env, timeout=30)

    def test_missing_file_keeps_todays_behaviour(self):
        self.assertIsNone(repo_factory.load(self.checkout))

    def test_reads_repo_and_differences_in_order(self):
        self.write(VALID)
        found = repo_factory.load(self.checkout)
        self.assertEqual((found.owner, found.name), ('rpmessner', 'demo'))
        self.assertEqual(found.path, self.file)
        self.assertEqual(found.differences, (('review', 'Run the Mac check on work_mac.'),
                                             ('build', 'Gate: scripts/gate.sh')))

    def test_accepts_the_mapping_source_form_and_no_differences(self):
        text = VALID.replace('source: rpmessner/skills', 'source:\n  owner: rpmessner\n  repo: skills')
        self.write(text.split('  differences:')[0] + '  differences: []\n')
        self.assertEqual(repo_factory.load(self.checkout).differences, ())

    def test_refuses_an_unknown_key_without_x_prefix(self):
        self.refused(VALID + 'gates: []\n', "unknown key 'gates'")
        self.write(VALID + 'x-other: kept\n')
        self.assertIsNotNone(repo_factory.load(self.checkout))

    def test_refuses_a_missing_or_foreign_source(self):
        self.refused(VALID.replace('source: rpmessner/skills\n', ''), 'source is required')
        self.refused(VALID.replace('rpmessner/skills', 'acme/factory'), 'must be the shared factory rpmessner/skills')
        self.refused(VALID.replace('rpmessner/skills', 'not a source'), 'source must be')
        self.refused(VALID.replace('path: factory', 'path: other'), "path must be 'factory'")

    def test_refuses_a_pinned_ref(self):
        self.refused(VALID.replace('rpmessner/skills', 'rpmessner/skills@main'), "pins ref 'main'")

    def test_refuses_selectors_the_shared_factory_does_not_export(self):
        self.refused(VALID.replace('    - builder\n', '    - builder\n    - missing-worker\n'),
                     "selects 'missing-worker'")
        self.refused(VALID + 'skills:\n  include:\n    - tdd\n', "'skills' is not exported")
        self.refused(VALID.replace('workers:\n  include:\n    - coordinator\n    - builder\n', ''),
                     'workers must be a selector')

    def test_refuses_bad_house_differences(self):
        self.refused(VALID.split('x-house:')[0], 'x-house mapping is required')
        self.refused(VALID.replace('stage: review', 'stage: deploy'), "stage 'deploy' is not a shared factory stage")
        self.refused(VALID.replace('note: Run the Mac check on work_mac.', 'when: later'),
                     "unknown key 'when'", 'note is required')
        self.refused(VALID.replace('    owner: rpmessner\n', ''), 'x-house.repo needs owner and name')

    def test_refuses_invalid_yaml(self):
        self.refused(VALID + 'source: again\n', "duplicate key 'source'")

    def test_refuses_a_file_naming_another_repo(self):
        self.refused(VALID.replace('name: demo', 'name: docket'), 'names rpmessner/docket',
                     "this checkout's GitHub remotes are demo")
        self.git('remote', 'set-url', 'origin', 'https://github.com/rpmessner/docket.git')
        self.assertEqual(repo_factory.load(self.checkout).name, 'docket')

    def test_a_fork_matches_by_repo_name(self):
        self.git('remote', 'set-url', 'origin', 'git@github.com:someone/demo.git')
        self.write(VALID)
        self.assertEqual(repo_factory.load(self.checkout).name, 'demo')
        self.git('remote', 'set-url', 'origin', 'git@github.com:someone/fork-of-demo.git')
        self.git('remote', 'add', 'upstream', 'ssh://git@github.com/rpmessner/demo')
        self.assertEqual(repo_factory.load(self.checkout).name, 'demo')

    def test_without_an_origin_the_name_is_not_compared(self):
        self.git('remote', 'remove', 'origin')
        self.write(VALID.replace('name: demo', 'name: docket'))
        self.assertEqual(repo_factory.load(self.checkout).name, 'docket')

    def test_refuses_a_symlinked_file(self):
        target = self.root / 'elsewhere.yaml'
        target.write_text(VALID)
        self.file.parent.mkdir(parents=True)
        self.file.symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'not a regular file'):
            repo_factory.load(self.checkout)

    def test_cli_shows_differences_and_fails_clearly(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('No repo factory file', result.stdout)
        result = self.cli('--require')
        self.assertEqual(result.returncode, 1)
        self.assertIn(f'missing repo factory file {self.file}', result.stderr)

        self.write(VALID)
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            f'Repo: rpmessner/demo ({self.file})',
            '- review: Run the Mac check on work_mac.',
            '- build: Gate: scripts/gate.sh'])

        self.write(VALID.replace('stage: review', 'stage: deploy'))
        result = self.cli(str(self.file))
        self.assertEqual(result.returncode, 1)
        self.assertIn('is invalid', result.stderr)
        self.assertIn("stage 'deploy'", result.stderr)

    def test_skills_own_file_passes(self):
        found = repo_factory.read(ROOT / '.factory/imports/house.yaml')
        self.assertEqual((found.owner, found.name), ('rpmessner', 'skills'))
        self.assertTrue(found.differences)


if __name__ == '__main__':
    unittest.main()
