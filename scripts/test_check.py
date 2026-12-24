from pathlib import Path
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest


# Spelled out so this file does not match the check it tests.
PRIVATE = '/'.join(['dev', 'work'])


REPO_FILE = '''source: rpmessner/skills
path: factory
workers:
  include:
    - coordinator
x-house:
  repo:
    owner: rpmessner
    name: skills
  differences:
    - stage: work
      note: Run the gate.
'''


class SourceCheckTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.home = root / 'home'
        self.home.mkdir()
        self.script = root / 'scripts/check.py'
        self.script.parent.mkdir()
        self.script.symlink_to(Path(__file__).resolve().with_name('check.py'))
        self.source = root / 'upstream skills'
        catalog = f'''[sources.example]
repo = "https://example.org/skills"
path = "{self.source}"
'''
        index = []
        for name in ('one', 'two'):
            folder = root / 'skills' / name
            folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Test\n---\n')
            index.append(f'- [{name}](skills/{name}/SKILL.md) Test')
            catalog += f'''[[skill]]
name = "{name}"
job = "Test"
mode = "adopt"
from = ["example:{name}"]
'''
        (root / 'catalog.toml').write_text(catalog)
        (root / 'README.md').write_text('\n'.join(index))
        factory = root / 'factory'
        (factory / 'workers' / 'coordinator').mkdir(parents=True)
        (factory / 'factory.yaml').write_text(
            'schemaVersion: "0.2.0"\n'
            'name: test\n'
            'repositories:\n'
            '  - owner: acme\n'
            '    name: app\n'
            'workerDefaults: {}\n'
            'blueprint:\n'
            '  worker: coordinator\n'
            '  start:\n'
            '    to: work\n'
            '  stages:\n'
            '    work:\n'
            '      worker: coordinator\n'
            '      prompt: Do work.\n'
            '      gates:\n'
            '        go:\n'
            '          prompt: Go.\n'
            '          outputs: go\n'
            '          x-approval: go\n'
            '        design-question:\n'
            '          prompt: Pick.\n'
            '          outputs: picked\n'
            '          x-approval: design\n'
            '        approve:\n'
            '          prompt: Approve.\n'
            '          outputs: approved\n'
            '          x-approval: pull-approve\n'
            '      to: end\n'
        )
        (factory / 'workers' / 'coordinator' / 'worker.md').write_text(
            '---\nworkerRole: foreman\nharness:\n  type: claude-code\n---\nCoordinate.\n'
        )
        self.factory = factory
        self.repo_file = root / '.factory/imports/house.yaml'
        self.repo_file.parent.mkdir(parents=True)
        self.repo_file.write_text(REPO_FILE)

    def sources_present(self):
        for name in ('one', 'two'):
            (self.source / name).mkdir(parents=True)

    def check(self):
        env = {**os.environ, 'HOME': str(self.home)}
        return subprocess.run([sys.executable, '-I', str(self.script)],
                              capture_output=True, text=True, env=env)

    def test_missing_source_prints_one_clone_command(self):
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.count('FAIL'), 1, result.stdout)
        line, summary = result.stdout.splitlines()
        self.assertIn('example:', line)
        self.assertIn(f"git clone https://example.org/skills '{self.source}'", line)
        self.assertIn('1 errors', summary)

    def test_present_source_prints_only_summary(self):
        for name in ('one', 'two'):
            (self.source / name).mkdir(parents=True)
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        self.assertIn('0 errors', result.stdout)

    def test_failing_factory_fails_gate(self):
        for name in ('one', 'two'):
            (self.source / name).mkdir(parents=True)
        (self.factory / 'factory.yaml').write_text(
            (self.factory / 'factory.yaml').read_text() + 'bogusKey: true\n'
        )
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('FAIL factory:', result.stdout)
        self.assertIn('bogusKey', result.stdout)

    def test_missing_repo_factory_file_fails_gate(self):
        self.sources_present()
        self.repo_file.unlink()
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL factory: missing this repo's factory file", result.stdout)

    def test_invalid_repo_factory_file_fails_gate(self):
        self.sources_present()
        self.repo_file.write_text(REPO_FILE.replace('stage: work', 'stage: deploy'))
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("stage 'deploy' is not a shared factory stage", result.stdout)

    def test_home_path_in_tracked_record_fails_gate(self):
        self.sources_present()
        (self.script.parent.parent / 'builds/sk-1').mkdir(parents=True)
        planted = self.script.parent.parent / 'builds/sk-1/brief.md'
        planted.write_text(f'Read {self.home}/dev/x and ~/dev/y\n')
        subprocess.run(['git', 'init', '-q', str(self.script.parent.parent)], check=True)
        subprocess.run(['git', '-C', str(self.script.parent.parent), 'add', 'builds'], check=True)
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('FAIL home path in builds/sk-1/brief.md', result.stdout)
        self.assertEqual(result.stdout.count('home path in'), 1, result.stdout)

    def test_tilde_home_in_tracked_record_passes_gate(self):
        self.sources_present()
        (self.script.parent.parent / 'builds/sk-1').mkdir(parents=True)
        (self.script.parent.parent / 'builds/sk-1/brief.md').write_text('Read ~/dev/x\n')
        subprocess.run(['git', 'init', '-q', str(self.script.parent.parent)], check=True)
        subprocess.run(['git', '-C', str(self.script.parent.parent), 'add', 'builds'], check=True)
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_repo_factory_file_must_name_skills(self):
        self.sources_present()
        self.repo_file.write_text(REPO_FILE.replace('name: skills', 'name: docket'))
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('x-house.repo must name this repo, rpmessner/skills', result.stdout)



class RenderedBudgetTest(unittest.TestCase):
    SCRIPTS = Path(__file__).resolve().parent

    def setUp(self):
        sys.path.insert(0, str(self.SCRIPTS))
        self.addCleanup(sys.path.remove, str(self.SCRIPTS))
        import check
        self.check = check

    def test_block_matches_pi_rendering(self):
        block = self.check.skill_block('a', 'b & <c>', '/fake/home/.agents/skills/a/SKILL.md')
        self.assertEqual(block, '  <skill>\n'
                                '    <name>a</name>\n'
                                '    <description>b &amp; &lt;c&gt;</description>\n'
                                '    <location>/fake/home/.agents/skills/a/SKILL.md</location>\n'
                                '  </skill>')

    def test_house_set_measures_rendered_block_with_given_home(self):
        root = self.SCRIPTS.parent
        chars, legacy = self.check.house_always_on(root, Path('/fake/home'))
        self.assertIn('/fake/home/.agents/skills/', self.check.skill_block('x', 'y', '/fake/home/.agents/skills/x/SKILL.md'))
        self.assertEqual(legacy, 2129)
        self.assertGreater(chars, 0)

    def test_house_set_within_few_percent_of_rendered_size(self):
        root = self.SCRIPTS.parent
        chars, _ = self.check.house_always_on(root, Path.home())
        self.assertLess(abs(chars - 14402) / 14402, 0.03, chars)

    def test_outside_skills_list_only_non_house_folders(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            for folder, name in (('.agents/skills', 'house-one'), ('.agents/skills', 'extra'), ('.pi/agent/skills', 'pi-extra')):
                (home / folder / name).mkdir(parents=True)
                (home / folder / name / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Outside\n---\n')
            found = self.check.outside_skills(home, {'house-one'})
            self.assertEqual([n for n, _, _ in found], ['extra', 'pi-extra'])
            expected = len(self.check.skill_block('extra', 'Outside', str(home / '.agents/skills/extra/SKILL.md'))) // 4
            self.assertEqual(found[0][1], expected)
            self.assertTrue(all(tokens > 0 for _, tokens, _ in found))

    def test_outside_skills_absent_folders_are_silent(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertEqual(self.check.outside_skills(Path(home), set()), [])

    def test_outside_skills_dedupe_by_real_path(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            target = home / '.pi/agent/skills/shared'
            target.mkdir(parents=True)
            (target / 'SKILL.md').write_text('---\nname: shared\ndescription: Outside\n---\n')
            (home / '.agents/skills').mkdir(parents=True)
            (home / '.agents/skills/shared').symlink_to(target)
            found = self.check.outside_skills(home, set())
            self.assertEqual([n for n, _, _ in found], ['shared'])


class PrivatePathTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        subprocess.run(['git', '-C', str(self.root), 'init', '-q'], check=True)
        spec = importlib.util.spec_from_file_location('house_check', Path(__file__).with_name('check.py'))
        self.check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.check)

    def plant(self, rel, text, tracked=True):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        if tracked:
            subprocess.run(['git', '-C', str(self.root), 'add', '--', rel], check=True)

    def test_tracked_home_relative_path_is_reported_with_line(self):
        self.plant('skills/x/SKILL.md', f'one\ntwo\nsee ~/{PRIVATE}/tools/verify\n')
        self.assertEqual(self.check.private_path_hits(self.root), [('skills/x/SKILL.md', 3)])

    def test_tracked_absolute_path_is_reported(self):
        self.plant('notes.md', f'/Users/someone/{PRIVATE}/app\n')
        self.assertEqual(self.check.private_path_hits(self.root), [('notes.md', 1)])

    def test_same_path_under_builds_is_skipped(self):
        self.plant('builds/sk-blx/brief.md', f'~/{PRIVATE}/app\n')
        self.assertEqual(self.check.private_path_hits(self.root), [])

    def test_untracked_file_is_not_scanned(self):
        self.plant('scratch.md', f'~/{PRIVATE}/app\n', tracked=False)
        self.assertEqual(self.check.private_path_hits(self.root), [])

    def test_similar_paths_are_not_reported(self):
        self.plant('doc.md', f'~/{PRIVATE}tree/app and ~/{PRIVATE}shop and ~/dev/utils\n')
        self.assertEqual(self.check.private_path_hits(self.root), [])

    def test_gate_fails_with_file_and_line(self):
        (self.root / 'scripts').mkdir()
        (self.root / 'scripts/check.py').symlink_to(Path(__file__).resolve().with_name('check.py'))
        (self.root / 'catalog.toml').write_text('')
        (self.root / 'README.md').write_text('')
        (self.root / 'skills').mkdir()
        self.plant('skills/x/SKILL.md', f'~/{PRIVATE}/app\n')
        result = subprocess.run([sys.executable, '-I', str(self.root / 'scripts/check.py')],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('FAIL private path: skills/x/SKILL.md:1', result.stdout)
