import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CONTRACT_PATH = Path(__file__).resolve().parents[1] / "skills/dispatch/scripts/consumer_contract.json"
CONTRACT_VERSION = json.loads(CONTRACT_PATH.read_text())["version"]


class LinkTest(unittest.TestCase):
    def run_link(self, home, *flags, check=True):
        env = dict(os.environ, HOME=str(home))
        script = Path(__file__).resolve().with_name("link.py")
        return subprocess.run(
            [sys.executable, script, *flags],
            env=env,
            text=True,
            capture_output=True,
            check=check,
        )

    def decl_path(self, home):
        return home / ".config/docket/consumer-contract/launcher.json"

    def test_declaration_dry_run_first_write_and_identical_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            decl = self.decl_path(home)
            dry = self.run_link(home)
            self.assertIn(str(decl), dry.stdout)
            self.assertFalse(decl.exists())
            self.assertFalse(decl.parent.exists())

            self.run_link(home, "--apply")
            self.assertEqual(json.loads(decl.read_text()), {"version": CONTRACT_VERSION})
            self.assertFalse((decl.parent / "guard-hook.json").exists())

            again = self.run_link(home)
            self.assertIn("0 actions", again.stdout)
            self.assertNotIn(str(decl), again.stdout)

    def test_declaration_upgrades_lower_version_and_replaces_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            decl = self.decl_path(home)
            decl.parent.mkdir(parents=True)
            decl.write_text('{"version":0}\n')
            self.run_link(home, "--apply")
            self.assertEqual(json.loads(decl.read_text()), {"version": CONTRACT_VERSION})

            for bad in ('not json', '[]', '{"version":1,"extra":true}', '{"version":true}', '{"version":-1}'):
                with self.subTest(bad=bad):
                    decl.write_text(bad)
                    self.run_link(home, "--apply")
                    self.assertEqual(json.loads(decl.read_text()), {"version": CONTRACT_VERSION})

    def test_declaration_preserves_higher_version_with_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            decl = self.decl_path(home)
            decl.parent.mkdir(parents=True)
            higher = {"version": CONTRACT_VERSION + 1}
            decl.write_text(json.dumps(higher) + "\n")
            res = self.run_link(home, "--apply")
            self.assertEqual(json.loads(decl.read_text()), higher)
            self.assertIn("warning", (res.stdout + res.stderr).lower())

    def test_declaration_refuses_symlink_file_or_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            decl = self.decl_path(home)
            outside = home / "outside.json"
            outside.write_text('{"version":0}\n')
            decl.parent.mkdir(parents=True)
            decl.symlink_to(outside)
            res = self.run_link(home, "--apply", check=False)
            self.assertNotEqual(res.returncode, 0)
            self.assertEqual(outside.read_text(), '{"version":0}\n')

            decl.unlink()
            decl.parent.rmdir()
            real_dir = home / "real-contract"
            real_dir.mkdir()
            decl.parent.symlink_to(real_dir)
            res = self.run_link(home, "--apply", check=False)
            self.assertNotEqual(res.returncode, 0)
            self.assertFalse((real_dir / "launcher.json").exists())

            decl.parent.unlink()
            parent = decl.parent.parent
            parent.rmdir()
            real_docket = home / "real-docket"
            real_docket.mkdir()
            parent.symlink_to(real_docket)
            res = self.run_link(home, "--apply", check=False)
            self.assertNotEqual(res.returncode, 0)
            self.assertFalse((real_docket / "consumer-contract").exists())

    def test_opt_in_migration_leaves_unrelated_links_and_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            codex = home / "dedicated"
            env = dict(os.environ, HOME=str(home), CODEX_DOCKET_HOME=str(codex))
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
