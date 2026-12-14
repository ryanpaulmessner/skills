import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("preview-cleanup.py")


class PreviewCleanupTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=SCRIPT.parent)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / "state.json"
        self.calls = self.root / "calls.jsonl"
        self.env = {**os.environ, "PATH": str(self.root), "STATE": str(self.state),
                    "CALLS": str(self.calls)}
        cli = self.root / "devserve"
        cli.write_text(f"#!{sys.executable}\n" + '''import json, os, pathlib, sys
state = pathlib.Path(os.environ["STATE"])
args = sys.argv[1:]
with open(os.environ["CALLS"], "a") as log:
    log.write(json.dumps(args) + "\\n")
if args == ["ls", "--json"]:
    if state.with_suffix(".removed").exists():
        if "FAIL_RELIST" in os.environ:
            sys.exit(os.environ["FAIL_RELIST"])
        if os.environ.get("MALFORMED_RELIST"):
            print("not json")
            sys.exit(0)
    if os.environ.get("FAIL_LIST"):
        sys.exit(4)
    print(state.read_text())
elif len(args) == 3 and args[0] == "down" and args[2] == "--drop-db":
    if os.environ.get("FAIL_DOWN"):
        sys.exit(5)
    data = json.loads(state.read_text())
    if not os.environ.get("KEEP_PREVIEW"):
        data["previews"] = [p for p in data["previews"] if p["unit"] != args[1]]
        state.write_text(json.dumps(data))
        state.with_suffix(".removed").touch()
else:
    sys.exit(6)
''')
        cli.chmod(0o755)

    def seed(self, previews):
        self.state.write_text(json.dumps({"previews": previews, "main_units": [
            {"unit": "foreman-web.service", "owner": "build-one"}]}))

    def run_cleanup(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              env=self.env, capture_output=True, text=True)

    def commands(self):
        return [json.loads(line) for line in self.calls.read_text().splitlines()]

    def test_drops_all_exact_owner_previews_and_leaves_others_and_mains(self):
        other = {"unit": "devserve-other.service", "owner": "build-one-more"}
        self.seed([{"unit": "devserve-a.service", "owner": "build-one"}, other,
                   {"unit": "devserve-b.service", "owner": "build-one", "state": "failed"}])
        result = self.run_cleanup("build-one")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(self.state.read_text())["previews"], [other])
        self.assertEqual(self.commands(), [["ls", "--json"],
            ["down", "devserve-a.service", "--drop-db"],
            ["down", "devserve-b.service", "--drop-db"], ["ls", "--json"]])

    def test_build_cleanup_preserves_try_it_until_explicit_cleanup(self):
        preview = {"unit": "devserve-try.service", "owner": "try-it-sk-a1b"}
        self.seed([preview, {"unit": "devserve-build.service", "owner": "build-one"}])
        self.assertEqual(self.run_cleanup("build-one").returncode, 0)
        self.assertEqual(json.loads(self.state.read_text())["previews"], [preview])
        self.assertEqual(self.run_cleanup("try-it-sk-a1b").returncode, 0)
        self.assertEqual(json.loads(self.state.read_text())["previews"], [])

    def stub_foreman(self):
        repo = self.root / "ticket-repo"
        repo.mkdir()
        cli = self.root / "foreman"
        cli.write_text(f"#!{sys.executable}\n" + f'''import json, os, sys
args = sys.argv[1:]
repo = {str(repo)!r}
if args[:3] == ["doc", "path", "report"]:
    assert os.getcwd() == "/"
    print(json.dumps({{"path": repo + "/builds/" + args[3] + "/report.md"}}))
elif args[0] == "show":
    assert os.getcwd() == repo
    expected = "docket" if os.path.isfile("docket.toml") else "foreman"
    assert os.path.basename(sys.argv[0]) == expected
    ticket = args[1]
    if os.environ.get("WARN_FOREMAN"):
        print(json.dumps({{"warning": "offline"}}))
    else:
        assert args == ["show", ticket, "--json"], "only offline ticket reads allowed"
        print(json.dumps({{"id": ticket, "status": os.environ.get("TICKET_STATUS", "closed" if ticket == "sk-closed" else "open")}}))
else:
    sys.exit(2)
''')
        cli.chmod(0o755)

    def test_cutover_uses_docket_outside_code_repo_then_in_ticket_repo(self):
        self.stub_foreman()
        repo = self.root / "ticket-repo"
        (repo / "docket.toml").write_text('prefix = "sk"\n')
        (self.root / "foreman").rename(self.root / "docket")
        self.seed([{"unit": "devserve-one.service", "owner": "try-it-sk-closed"}])
        result = self.run_cleanup("--list-stale")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ticket closed", result.stdout)

    def test_legacy_repo_uses_foreman_for_show_even_with_docket_installed(self):
        self.stub_foreman()
        (self.root / "docket").symlink_to(self.root / "foreman")
        self.seed([{"unit": "devserve-one.service", "owner": "try-it-sk-closed"}])
        result = self.run_cleanup("--list-stale")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ticket closed", result.stdout)

    def test_list_stale_resolves_ticket_repo_and_never_removes(self):
        self.stub_foreman()
        rows = [{"unit": f"devserve-{ticket}.service", "owner": f"try-it-{ticket}"}
                for ticket in ["sk-closed", "fm-old", "sk-live"]]
        rows.append({"unit": "devserve-build.service", "owner": "build-one"})
        self.seed(rows)
        result = self.run_cleanup("--list-stale")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("devserve-sk-closed.service\ttry-it-sk-closed\tsk-closed\tticket closed", result.stdout)
        self.assertNotIn("devserve-fm-old.service", result.stdout)
        self.assertNotIn("devserve-sk-live.service", result.stdout)
        self.assertEqual(json.loads(self.state.read_text())["previews"], rows)
        self.assertEqual(self.commands(), [["ls", "--json"]])

    def test_open_and_in_progress_previews_are_retained_with_only_offline_reads(self):
        self.stub_foreman()
        rows = [{"unit": "devserve-a.service", "owner": "try-it-sk-live"}]
        self.seed(rows)
        for status in ["open", "in_progress"]:
            with self.subTest(status=status):
                self.env["TICKET_STATUS"] = status
                result = self.run_cleanup("--list-stale")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr, "")
                self.assertEqual(json.loads(self.state.read_text())["previews"], rows)
        self.assertEqual(self.commands(), [["ls", "--json"]] * 2)

    def test_list_stale_read_failure_is_unknown_not_empty(self):
        self.stub_foreman()
        self.seed([{"unit": "devserve-a.service", "owner": "try-it-sk-live"}])
        for key, value in [("WARN_FOREMAN", "1"), ("TICKET_STATUS", ""), ("TICKET_STATUS", "unexpected")]:
            self.env[key] = value
            result = self.run_cleanup("--list-stale")
            del self.env[key]
            self.assertEqual(result.returncode, 1)
            self.assertIn("status unknown", result.stderr)
            self.assertEqual(result.stdout, "")
        self.assertEqual(self.commands(), [["ls", "--json"]] * 3)

    def test_owner_and_list_stale_are_mutually_exclusive(self):
        result = self.run_cleanup("try-it-sk-a1b", "--list-stale")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.calls.exists())

    def test_empty_owner_is_rejected_before_listing(self):
        self.seed([])
        result = self.run_cleanup("")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.calls.exists())

    def test_malformed_listing_is_rejected_before_any_drop(self):
        for payload in ["not json", "{}", '{"previews": {}}',
                        '{"previews": [{"owner": "build-one", "unit": "devserve-a.service"}, {}]}']:
            with self.subTest(payload=payload):
                self.state.write_text(payload)
                self.calls.write_text("")
                result = self.run_cleanup("build-one")
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.commands(), [["ls", "--json"]])

    def test_no_owned_previews_is_successful_and_repeatable(self):
        self.seed([])
        for _ in range(2):
            result = self.run_cleanup("build-one")
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.commands(), [["ls", "--json"]] * 4)

    def test_failed_list_or_drop_or_remaining_preview_blocks_closeout(self):
        for failure in ["FAIL_LIST", "FAIL_DOWN", "KEEP_PREVIEW"]:
            with self.subTest(failure=failure):
                self.seed([{"unit": "devserve-a.service", "owner": "build-one"}])
                self.env[failure] = "1"
                result = self.run_cleanup("build-one")
                del self.env[failure]
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("keep the session window", result.stderr)
                self.assertEqual(len(json.loads(self.state.read_text())["previews"]), 1)

    def test_failed_relist_reports_bounded_diagnostic_without_repeating_drop(self):
        other = {"unit": "devserve-other.service", "owner": "build-one-more"}
        self.seed([{"unit": "devserve-a.service", "owner": "build-one"}, other])
        self.env["FAIL_RELIST"] = "devserve: registry unavailable\r\n\x1b[31mtoken=private\x1b[0m"
        result = self.run_cleanup("build-one")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.commands(), [["ls", "--json"],
            ["down", "devserve-a.service", "--drop-db"], ["ls", "--json"]])
        self.assertEqual(json.loads(self.state.read_text())["previews"], [other])
        self.assertIn("keep the session window", result.stderr)
        self.assertIn("devserve: registry unavailable", result.stderr)
        self.assertIn("devserve ls --json", result.stderr)
        self.assertIn("exit status 1", result.stderr)
        self.assertNotIn("private", result.stderr)
        self.assertNotIn("\x1b", result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)

    def test_long_relist_diagnostic_is_truncated(self):
        self.seed([{"unit": "devserve-a.service", "owner": "build-one"}])
        self.env["FAIL_RELIST"] = "devserve: " + "x" * 2000
        result = self.run_cleanup("build-one")
        self.assertEqual(result.returncode, 1)
        self.assertIn("devserve: xxx", result.stderr)
        self.assertTrue(result.stderr.endswith("...\n"))
        self.assertLess(len(result.stderr), 650)

    def test_malformed_relist_keeps_session_without_repeating_drop(self):
        self.seed([{"unit": "devserve-a.service", "owner": "build-one"}])
        self.env["MALFORMED_RELIST"] = "1"
        result = self.run_cleanup("build-one")
        self.assertEqual(result.returncode, 1)
        self.assertIn("keep the session window", result.stderr)
        self.assertEqual(self.commands(), [["ls", "--json"],
            ["down", "devserve-a.service", "--drop-db"], ["ls", "--json"]])

    def test_missing_devserve_blocks_closeout(self):
        (self.root / "devserve").unlink()
        result = self.run_cleanup("build-one")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("keep the session window", result.stderr)


if __name__ == "__main__":
    unittest.main()
