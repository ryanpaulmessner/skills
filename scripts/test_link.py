import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FAKE_DOCKET = runpy.run_path(str(ROOT / 'skills/dispatch/scripts/test_docket_contract.py'))['fake_docket']


class LinkCLI(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.env = FAKE_DOCKET(self.root)
        self.home = self.root / 'home'
        self.folder = self.home / '.config/docket/consumer-contract'

    def link(self, *args):
        return subprocess.run([sys.executable, ROOT / 'scripts/link.py', *args],
                              env=self.env, capture_output=True, text=True)

    def assert_dispatch_linked(self):
        for harness in ('.agents', '.claude'):
            link = self.home / harness / 'skills/dispatch'
            self.assertTrue(link.is_symlink(), f'missing skill link at {link}')
            self.assertEqual(link.resolve(), ROOT / 'skills/dispatch')

    def test_apply_links_dispatch_and_declares_v1_without_touching_guard(self):
        self.folder.mkdir(parents=True)
        guard = self.folder / 'guard-hook.json'
        guard.write_text('{"version":99}\n')
        result = self.link('--apply')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_dispatch_linked()
        declaration = self.folder / 'launcher.json'
        self.assertTrue(declaration.is_file(), f'missing {declaration}')
        executable = (ROOT / 'skills/dispatch/scripts/coordinator-start').resolve(strict=True)
        self.assertEqual(json.loads(declaration.read_text()),
                         {'version': 1, 'issue_chat': True, 'executable': str(executable)})
        self.assertEqual(guard.read_text(), '{"version":99}\n')
        self.assertFalse((self.root / 'xdg').exists())

    def test_dry_run_only_reports_even_with_incompatible_docket(self):
        self.env['TEST_DOCKET_CONTRACT'] = '{"version":2}'
        result = self.link()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(' (dry run; pass --apply)', result.stdout)
        self.assertIn('--apply will check Docket\'s contract and declare the launcher', result.stdout)
        self.assertIn('/skills/dispatch -> ', result.stdout)
        for name in ('.agents', '.claude', '.config'):  # Apple's Python makes ~/Library by itself.
            self.assertFalse((self.home / name).exists(), name)
        self.assertFalse((self.root / 'xdg').exists())

    def test_incompatible_docket_still_links_and_leaves_previous_declaration(self):
        self.folder.mkdir(parents=True)
        launcher = self.folder / 'launcher.json'
        launcher.write_text('{"version":99}\n')
        contract = json.loads(self.env['TEST_DOCKET_CONTRACT'])
        contract['pickup_values'].append('unexpected_pickup')
        self.env['TEST_DOCKET_CONTRACT'] = json.dumps(contract)
        result = self.link('--apply')
        self.assertNotEqual(result.returncode, 0)
        self.assert_dispatch_linked()
        self.assertIn('link: launcher not declared: unknown pickup value(s): unexpected_pickup', result.stderr)
        self.assertEqual(launcher.read_text(), '{"version":99}\n')

    def test_missing_docket_still_links_without_declaring(self):
        empty_bin = self.root / 'empty-bin'
        empty_bin.mkdir()
        self.env['PATH'] = str(empty_bin)
        result = self.link('--apply')
        self.assertNotEqual(result.returncode, 0)
        self.assert_dispatch_linked()
        self.assertIn('link: launcher not declared: could not read docket contract --json', result.stderr)
        self.assertFalse(self.folder.exists())

    def test_declaration_replaces_invalid_and_preserves_a_newer_version(self):
        self.folder.mkdir(parents=True)
        launcher = self.folder / 'launcher.json'
        for bad in ('not json', '[]', '{"version":true}', '{"version":-1}', '{"version":0}'):
            with self.subTest(bad=bad):
                launcher.write_text(bad)
                self.assertEqual(self.link('--apply').returncode, 0)
                self.assertEqual(json.loads(launcher.read_text())['version'], 1)
        launcher.write_text('{"version":2}\n')
        result = self.link('--apply')
        self.assertIn('warning', result.stderr)
        self.assertEqual(launcher.read_text(), '{"version":2}\n')

    def test_declaration_refuses_symlink_file_or_folder(self):
        outside = self.root / 'outside'
        outside.mkdir()
        kept = outside / 'launcher.json'
        kept.write_text('{"version":0}\n')
        docket = self.folder.parent
        for link, target in ((self.folder / 'launcher.json', kept), (self.folder, outside), (docket, outside)):
            with self.subTest(link=link.name):
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(target)
                result = self.link('--apply')
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('through a symlink', result.stderr)
                self.assertEqual(kept.read_text(), '{"version":0}\n')
                self.assertEqual([p.name for p in outside.iterdir()], ['launcher.json'])
                link.unlink()
                if link != docket:
                    link.parent.rmdir()

    def test_opt_in_migration_leaves_unrelated_links_and_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            codex = home / "dedicated"
            env = dict(self.env, HOME=str(home), CODEX_DOCKET_HOME=str(codex))
            script = Path(__file__).resolve().with_name("link.py")

            def invoke(*flags):
                return subprocess.check_output([sys.executable, script, *flags], env=env, text=True)

            self.assertNotIn(str(codex), invoke())
            self.assertIn(str(codex), invoke("--codex-docket"))
            for name in (".agents", ".claude", "dedicated"):
                self.assertFalse((home/name).exists())
            target = codex / "skills"
            target.mkdir(parents=True)
            old = home / "old"
            (target / "dispatch").symlink_to(old / "skills/dispatch")
            (target / "retired").symlink_to(old / "skills/retired")
            (target / "unrelated").symlink_to(home / "absent")
            (target / "tickets").mkdir()
            args = ("--codex-docket", "--replace-from", str(old))
            invoke(*args, "--apply")
            self.assertEqual((target / "dispatch").resolve(), script.parents[1] / "skills/dispatch")
            self.assertFalse((target / "retired").is_symlink())
            self.assertTrue((target / "unrelated").is_symlink())
            self.assertFalse((target / "tickets").is_symlink())
            self.assertIn("0 actions", invoke(*args))


if __name__ == '__main__':
    unittest.main()
