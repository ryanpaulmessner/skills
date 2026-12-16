import ast
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / 'skills/dispatch/scripts/house_toml.py'
DOCKET = '''repos = [
    '~/dev/one', # linked repo
    "/tmp/two#2",
]
[builds]
global = 8
active = true
'''


class CompatibilityTest(unittest.TestCase):
    def test_configs(self):
        reader = runpy.run_path(str(READER))
        parse = reader['parse_subset']
        self.assertEqual(parse(DOCKET), {'repos': ['~/dev/one', '/tmp/two#2'],
                                        'builds': {'global': 8, 'active': True}})
        catalog = (ROOT / 'catalog.toml').read_text(encoding='utf-8')
        self.assertIn('dispatch', [entry['name'] for entry in parse(catalog)['skill']])
        app = parse(self.apps())['apps'][0]
        self.assertEqual(app['ports'], [4700, 4799])
        self.assertEqual(app['env'], {'APP_ROLE': 'web'})
        if reader['tomllib'] is not None:
            for text in (catalog, DOCKET, self.apps()):
                self.assertEqual(parse(text), reader['tomllib'].loads(text))

    def apps(self):
        docs = (ROOT / 'skills/devserve/configuration.md').read_text()
        return '[[apps]]' + docs.split('[[apps]]', 1)[1].split('```', 1)[0]

    def test_linked_devserve(self):
        with tempfile.TemporaryDirectory() as directory:
            skill = Path(directory) / 'devserve'
            skill.symlink_to(ROOT / 'skills/devserve')
            scripts = skill / 'scripts'
            self.assertTrue((scripts / 'house_toml.py').samefile(READER))
            result = subprocess.run([sys.executable, str(scripts / 'devserve'), '--help'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

            detached = Path(directory) / 'detached'
            detached.write_bytes((scripts / 'devserve').read_bytes())
            result = subprocess.run([sys.executable, '-I', str(detached), '--help'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(len(result.stderr.splitlines()), 1)
            self.assertIn('house_toml', result.stderr)

    def test_refuses_unsupported_or_invalid_lines(self):
        parse = runpy.run_path(str(READER))['parse_subset']
        for line in ('name = "ok" junk', 'a = 01', 'a = 2020-01-01', 'a = [1,,2]',
                     'a = ["a" "b"]', 'a = [', 'a = { X = "a", X = "b" }',
                     'a = [[1]]', 'a = "bad\\q"', 'a = 1.5', '[x]', '[[x]]'):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, 'line 2'):
                parse('[x]\n' + line)
        with self.assertRaisesRegex(ValueError, 'line 3'):
            parse('repos = [\n"one",\nfalse]')

    def test_script_compatibility(self):
        folders = [ROOT / 'scripts', ROOT / 'pi/house-guard', *ROOT.glob('skills/*/scripts')]
        for folder in folders:
            for path in folder.iterdir():
                if not path.is_file() or path.suffix not in ('', '.py'):
                    continue
                source = path.read_text()
                if not path.suffix and 'python' not in source.partition('\n')[0]:
                    continue
                with self.subTest(path=path):
                    tree = ast.parse(source, filename=str(path), feature_version=(3, 9))
                    if path.resolve() == READER:
                        continue
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            self.assertNotIn('tomllib', [n.name for n in node.names])
                        elif isinstance(node, ast.ImportFrom):
                            self.assertNotEqual(node.module, 'tomllib')
