import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LinkedCostTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.env = dict(PATH=os.environ["PATH"], HOME=folder.name, GIT_CONFIG_NOSYSTEM="1")
        self.claude = self.home / ".claude/skills"
        self.agents = self.home / ".agents/skills"
        self.codex = self.home / ".codex-docket/skills"

    def skill(self, path, name, description):
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {description}\n---\n")
        return path

    def measure(self, expected, root=ROOT, *args):
        result = subprocess.run([sys.executable, "-B", "-W", "always", root / "scripts/linked_cost.py", *args],
                                env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, expected + "\n")

    def test_absent_harnesses(self):
        self.measure("Extra linked skills: 0, always-on ~0 tokens, skipped 0")
        self.assertFalse(self.claude.exists())
        self.assertFalse(self.agents.exists())
        self.assertFalse(self.codex.parent.exists())

    def test_codex_counts_unique_link_and_shares_alias_with_agents(self):
        self.codex.mkdir(parents=True)
        self.agents.mkdir(parents=True)
        work = self.skill(self.home / "private", "work", "Secretly")
        (self.agents / "shared").symlink_to(work)
        (self.codex / "alias").symlink_to(self.agents / "shared")
        other = self.skill(self.home / "other", "more", "Test")
        (self.codex / "unique").symlink_to(other)
        self.measure("Extra linked skills: 2, always-on ~5 tokens, skipped 0")

    def test_codex_home_override_replaces_default_without_creating_directories(self):
        self.codex.mkdir(parents=True)
        (self.codex / "broken").symlink_to(self.home / "missing")
        override = self.home / "alternate"
        self.env["CODEX_DOCKET_HOME"] = str(override)
        self.measure("Extra linked skills: 0, always-on ~0 tokens, skipped 0")
        self.assertFalse(override.exists())
        (override / "skills").mkdir(parents=True)
        work = self.skill(self.home / "private", "work", "Secretly")
        (override / "skills/unique").symlink_to(work)
        self.measure("Extra linked skills: 1, always-on ~3 tokens, skipped 0")

    def test_private_totals_across_harnesses(self):
        self.claude.mkdir(parents=True)
        self.agents.mkdir(parents=True)
        work = self.skill(self.home / "private", "work", "Secretly")
        (self.claude / "alias").symlink_to(work)
        (self.agents / "another-alias").symlink_to("../../private")
        (self.agents / "house").symlink_to(ROOT / "skills/dispatch")
        self.skill(self.claude / "unlinked", "skip", "Unlinked")
        other = self.skill(self.home / "more", "more", "Test")
        (self.agents / "unique").symlink_to(other)
        self.measure("Extra linked skills: 2, always-on ~5 tokens, skipped 0")

    def test_bad_links_do_not_disclose_names_paths_or_contents(self):
        self.agents.mkdir(parents=True)
        (self.agents / "broken").symlink_to(self.home / "missing")
        (self.agents / "loop").symlink_to("loop")
        for name, data in (("invalid", b"private\xff"), ("empty", b"---\nname: hidden\n---\n"),
                           ("malformed", b"secret"), ("manual", b"---\nname: test\n"
                            b"description: Secretly\ndisable-model-invocation: true\n---\n")):
            path = self.home / name
            path.mkdir()
            (path / "SKILL.md").write_bytes(data)
            (self.agents / name).symlink_to(path)
        self.measure("Extra linked skills: 1, always-on ~0 tokens, skipped 5")

    def house_repo(self):
        repo = self.home / "main"
        self.skill(repo / "skills/example", "example", "House")
        (repo / "docket.toml").touch()
        (repo / "scripts").mkdir()
        for name in ("check.py", "check_factory.py", "house_toml.py", "link.py", "linked_cost.py"):
            shutil.copyfile(ROOT / "scripts" / name, repo / "scripts" / name)
        for args in (["init"], ["add", "."], ["commit", "-m", "Fixture"]):
            subprocess.run(["git", "-C", repo, "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", *args], env=self.env,
                           capture_output=True, check=True)
        return repo

    def test_main_checkout_links_are_house_skills_from_another_worktree(self):
        repo = self.house_repo()
        other = self.home / "other"
        subprocess.run(["git", "-C", repo, "worktree", "add", "--detach", other],
                       env=self.env, capture_output=True, check=True)
        self.agents.mkdir(parents=True)
        (self.agents / "example").symlink_to(repo / "skills/example")
        self.measure("Extra linked skills: 0, always-on ~0 tokens, skipped 0", other)

    def test_invalid_checkout_is_rejected_without_printing_private_path(self):
        private = self.home / "private"
        private.symlink_to(private)
        for path in (private, self.home / "missing"):
            result = subprocess.run([sys.executable, "-B", ROOT / "scripts/linked_cost.py",
                                     "--house-checkout", path], env=self.env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("--house-checkout", result.stderr)
            self.assertNotIn(str(self.home), result.stderr)

    def test_second_clone_exclusion_preserves_same_name_work_skill(self):
        repo = self.house_repo()
        clone = self.home / "second clone"
        subprocess.run(["git", "clone", "--local", repo, clone],
                       env=self.env, capture_output=True, check=True)
        self.agents.mkdir(parents=True)
        (self.agents / "example").symlink_to(clone / "skills/example")
        self.measure("Extra linked skills: 0, always-on ~0 tokens, skipped 0",
                     repo, "--house-checkout", clone)
        work = self.skill(self.home / "work/skills/example", "example", "Different")
        self.claude.mkdir(parents=True)
        (self.claude / "example").symlink_to(work)
        self.measure("Extra linked skills: 1, always-on ~4 tokens, skipped 0",
                     repo, "--house-checkout", clone)
