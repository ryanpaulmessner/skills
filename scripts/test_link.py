import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class LinkTest(unittest.TestCase):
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
