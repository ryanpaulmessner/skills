from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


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
