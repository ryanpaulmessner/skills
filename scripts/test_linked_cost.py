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
        self.claude = self.home / ".claude/skills"
        self.agents = self.home / ".agents/skills"

    def measure(self, expected, root=ROOT):
        result = subprocess.run([sys.executable, "-B", "-W", "always", root / "scripts/linked_cost.py"],
                                env=dict(os.environ, HOME=str(self.home)), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, expected + "\n")

    def test_absent_harnesses(self):
        self.measure("Extra linked skills: 0, always-on ~0 tokens, skipped 0")
        self.assertFalse(self.claude.exists())
        self.assertFalse(self.agents.exists())

    def test_private_totals_across_harnesses(self):
        self.claude.mkdir(parents=True)
        self.agents.mkdir(parents=True)
        work = self.home / "private"
        work.mkdir()
        (work / "SKILL.md").write_text("---\nname: work\ndescription: Secretly\n---\n")
        (self.claude / "alias").symlink_to(work)
        (self.agents / "another-alias").symlink_to("../../private")
        (self.agents / "house").symlink_to(ROOT / "skills/dispatch")
        local = self.claude / "unlinked"
        local.mkdir()
        (local / "SKILL.md").write_text("---\nname: skip\ndescription: Unlinked\n---\n")
        other = self.home / "more"
        other.mkdir()
        (other / "SKILL.md").write_text("---\nname: more\ndescription: Test\n---\n")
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

    def test_main_checkout_links_are_house_skills_from_another_worktree(self):
        repo = self.home / "main"
        skill = repo / "skills/example"
        skill.mkdir(parents=True)
        (repo / "docket.toml").touch()
        (skill / "SKILL.md").write_text("---\nname: example\ndescription: House\n---\n")
        (repo / "scripts").mkdir()
        for name in ("check.py", "house_toml.py", "link.py", "linked_cost.py"):
            shutil.copyfile(ROOT / "scripts" / name, repo / "scripts" / name)
        other = self.home / "other"
        env = dict(PATH=os.environ["PATH"], HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1")
        for args in (["init"], ["add", "."], ["commit", "-m", "Fixture"],
                     ["worktree", "add", "--detach", other]):
            subprocess.run(["git", "-C", repo, "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", *args], env=env,
                           capture_output=True, check=True)
        self.agents.mkdir(parents=True)
        (self.agents / "example").symlink_to(skill)
        self.measure("Extra linked skills: 0, always-on ~0 tokens, skipped 0", other)
