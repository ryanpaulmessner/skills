import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CATALOG = """[budget]
always_on_tokens = 100

[[skill]]
name = "dispatch"
job = "example"
mode = "own"
"""
SKILL = """---
name: dispatch
description: Test
---
"""


class CatalogHookTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="catalog test ")
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name)
        self.env = dict(PATH=os.environ["PATH"], HOME=folder.name, GIT_CONFIG_NOSYSTEM="1")
        (self.repo / "docket.toml").touch()
        self.git("init", "--quiet")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        for name in ("scripts/check.py", "scripts/check_factory.py", ".factory/imports/house.yaml",
                     "scripts/house_toml.py",
                     "skills/dispatch/scripts/house_toml.py", "hooks/pre-commit"):
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, path, follow_symlinks=False)
        shutil.copytree(ROOT / "factory", self.repo / "factory", ignore=shutil.ignore_patterns("__pycache__"))
        self.hook = self.repo / ".git/hooks/pre-commit"
        self.hook.symlink_to(self.repo / "hooks/pre-commit")
        self.catalog = self.repo / "catalog.toml"
        self.catalog.write_text(CATALOG)
        self.skill = self.repo / "skills/dispatch/SKILL.md"
        self.skill.write_text(SKILL)
        (self.repo / "README.md").write_text("- [dispatch](skills/dispatch/SKILL.md) Example\n")
        self.git("add", ".")

    def git(self, *args, check=True):
        return subprocess.run(["git", "-C", self.repo, *args], env=self.env, check=check,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def commit(self):
        return self.git("commit", "-m", "Fixture", check=False)

    def assert_gate_passed(self, result):
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertRegex(result.stdout, r"1 skills, always-on \d+ chars = ~\d+/100 tokens .*, 0 errors")

    def test_unstaged_repair_cannot_hide_staged_gap(self):
        self.catalog.write_text("")
        self.git("add", "catalog.toml")
        self.catalog.write_text(CATALOG)
        result = self.commit()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("skills/dispatch: no catalog entry", result.stdout)
        self.assertEqual(self.catalog.read_text(), CATALOG)
        self.assertEqual(self.git("show", ":catalog.toml").stdout, "")

    def test_valid_index_passes_with_broken_worktree(self):
        self.skill.unlink()
        (self.repo / "scripts/check.py").write_text("raise SystemExit(1)")
        self.assert_gate_passed(self.commit())
        self.assertEqual(self.git("show", "HEAD:skills/dispatch/SKILL.md").stdout, SKILL)
        self.assertFalse(self.skill.exists())

    def test_excessive_description_blocks_commit(self):
        self.skill.write_text(SKILL.replace("Test", "Too long " * 40))
        self.git("add", "skills")
        result = self.commit()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertRegex(result.stdout, r"budget: always-on ~\d+ tokens exceeds 100")

    def test_missing_source_blocks_commit(self):
        self.catalog.write_text(CATALOG + """
from = ["example:skill"]
[sources.example]
path = "~/absent"
""")
        self.git("add", "catalog.toml")
        result = self.commit()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("source path ~/absent missing", result.stdout)

    def test_existing_shell_hook_can_chain_and_remove_check(self):
        self.hook.unlink()
        original = "#!/bin/sh\necho 'existing hook'\ntest ! -f veto || exit 1\nexit 0\n"
        call = "hooks/pre-commit || exit $?\n"
        self.hook.write_text(original.replace("exit 0", call + "exit 0"))
        self.hook.chmod(0o755)
        (self.repo / "veto").touch()
        result = self.commit()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("existing hook", result.stdout)
        (self.repo / "veto").unlink()
        self.catalog.write_text("")
        self.git("add", "catalog.toml")
        result = self.commit()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("existing hook", result.stdout)
        self.assertIn("no catalog entry", result.stdout)
        self.hook.write_text(self.hook.read_text().replace(call, ""))
        self.assertEqual(self.hook.read_text(), original)
        result = self.commit()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("existing hook", result.stdout)

    def test_intent_to_add_is_not_part_of_the_commit(self):
        pending = self.repo / "skills/pending/SKILL.md"
        pending.parent.mkdir()
        pending.write_text(SKILL)
        self.git("add", "--intent-to-add", "skills/pending")
        self.assert_gate_passed(self.commit())

    def test_path_limited_commit_uses_gits_temporary_index(self):
        self.git("commit", "-m", "Baseline")
        self.catalog.write_text("")
        self.git("add", "catalog.toml")
        self.skill.write_text(SKILL.replace("Test", "Next"))
        result = self.git("commit", "-m", "Skill only", "--", "skills", check=False)
        self.assert_gate_passed(result)
        self.assertEqual(self.git("show", ":catalog.toml").stdout, "")

    def test_removing_link_restores_default_behavior(self):
        self.catalog.write_text("")
        self.git("add", "catalog.toml")
        self.assertIn("no catalog entry", self.commit().stdout)
        self.hook.unlink()
        result = self.commit()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_unstaged_attributes_cannot_change_catalog(self):
        self.git("config", "filter.empty.smudge", "cat >/dev/null")
        (self.repo / ".gitattributes").write_text("catalog.toml filter=empty\n")
        self.assert_gate_passed(self.commit())
