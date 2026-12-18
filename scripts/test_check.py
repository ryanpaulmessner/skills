from pathlib import Path
import importlib.util
import subprocess
import sys
import tempfile
import unittest

# Spelled out so this file does not match the check it tests.
PRIVATE = '/'.join(['dev', 'work'])


class SourceCheckTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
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

    def check(self):
        return subprocess.run([sys.executable, '-I', str(self.script)],
                              capture_output=True, text=True)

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
