"""Runner behaviour at its public seams (spec checks 2 and 6). The exec adapter is driven by a fake `codex`
binary written into a temp dir; no model is called. The hook proof runs the real hook scripts."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock

import build_fixtures as bf
import runner
from runner import Budget, Halt, Refusal


def fake_binary(bindir, body):
    path = os.path.join(bindir, "codex")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("#!/bin/sh\n" + body)
    os.chmod(path, 0o755)
    return path


class StartRefusal(unittest.TestCase):
    def test_refuses_when_either_key_is_set_even_empty(self):
        for name in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
            for value in ("sk-test", ""):
                with self.subTest(name=name, value=value):
                    with self.assertRaises(Refusal) as caught:
                        runner.check_start({name: value})
                    self.assertIn(name, str(caught.exception))

    def test_starts_without_either_key(self):
        runner.check_start({"PATH": "/usr/bin"})  # no exception

    def test_main_refuses_before_any_work(self):
        saved = dict(os.environ)
        try:
            os.environ["OPENAI_API_KEY"] = ""
            out = os.path.join(tempfile.mkdtemp(), "never.json")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(runner.main(["--out", out]), 3)
            self.assertFalse(os.path.exists(out))
        finally:
            os.environ.clear()
            os.environ.update(saved)


class Classification(unittest.TestCase):
    def test_usage_limit_wins_over_auth_and_exit_status(self):
        self.assertEqual(runner.classify(1, "", "usage limit reached; 401 unauthorized"), "usage_limit")

    def test_auth_marker_on_stderr_is_an_auth_error_even_on_exit_zero(self):
        self.assertEqual(runner.classify(0, "", "Error: not logged in"), "auth_error")

    def test_nonzero_without_markers_is_nonzero_exit(self):
        self.assertEqual(runner.classify(3, "", "crashed"), "nonzero_exit")

    def test_clean_exit_is_success(self):
        self.assertEqual(runner.classify(0, "all good", ""), "success")

    def test_completed_turn_on_clean_exit_is_success_despite_stderr_warnings(self):
        # Phase 0b, real CLI: a finished episode (exit 0, turn.completed) with the user's tracker MCP server
        # signed out logs this on stderr. It was misread as an auth error and both attempts were lost.
        stdout = '{"type":"turn.completed","usage":{"input_tokens":1,"output_tokens":1}}\n'
        stderr = ('WARN codex_mcp_startup: MCP server unavailable server_name="tracker" '
                  'reason="authentication required; sign in to the MCP server"\n')
        self.assertEqual(runner.classify(0, stdout, stderr), "success")

    def test_real_codex_usage_limit_event_is_a_usage_limit(self):
        # The JSON lines `codex exec --json` 0.178 printed for a 429 usage_limit_reached, exit 1 (mock model probe).
        stdout = ('{"type":"error","message":"You\u2019ve hit your usage limit. Visit '
                  'https://chatgpt.com/settings/usage to purchase more credits or try again at Dec 21st, 2026 9:02 PM."}\n')
        self.assertEqual(runner.classify(1, stdout, "Reading additional input from stdin."), "usage_limit")

    def test_review_text_mentioning_error_words_is_not_an_error(self):
        review = "Finding: the retry ignores a usage limit and treats 401 Unauthorized as fatal.\n```findings\n[]\n```"
        self.assertEqual(runner.classify(0, review, ""), "success")


class EpisodeOutcomes(unittest.TestCase):
    """Each fake outcome, through run_episode, handled per decisions 15 and 16."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="runner-test-")
        cls.repo = os.path.join(cls.tmp, "repo")
        os.makedirs(cls.repo)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def bin_for(self, outcome):
        bindir = tempfile.mkdtemp(dir=self.tmp)
        return runner.write_fake_codex(bindir, outcome)

    def test_success_returns_output_for_scoring_after_one_attempt(self):
        budget = Budget()
        result = runner.run_episode(self.bin_for("success"), self.repo, "review", budget)
        self.assertEqual(result["outcome"], "success")
        self.assertEqual(len(result["attempts"]), 1)
        self.assertIn("```findings", result["review"])
        self.assertEqual(budget.attempts, 1)

    def test_nonzero_exit_is_retried_once_then_halts(self):
        budget = Budget()
        with self.assertRaises(Halt) as caught:
            runner.run_episode(self.bin_for("nonzero_exit"), self.repo, "review", budget)
        self.assertEqual(budget.attempts, 2)
        self.assertEqual([a["outcome"] for a in caught.exception.attempts], ["nonzero_exit", "nonzero_exit"])
        self.assertIn("fake: crashed", caught.exception.attempts[0]["stderr_tail"])
        self.assertIn("infrastructure failure twice", caught.exception.reason)

    def test_cap_halt_mid_episode_keeps_the_attempt_log(self):
        budget = Budget(attempt_cap=1)
        with self.assertRaises(Halt) as caught:
            runner.run_episode(self.bin_for("nonzero_exit"), self.repo, "review", budget)
        self.assertIn("attempt cap", caught.exception.reason)
        self.assertEqual([a["outcome"] for a in caught.exception.attempts], ["nonzero_exit"])

    def test_auth_error_is_handled_like_nonzero_exit(self):
        budget = Budget()
        with self.assertRaises(Halt):
            runner.run_episode(self.bin_for("auth_error"), self.repo, "review", budget)
        self.assertEqual(budget.attempts, 2)

    def test_usage_limit_halts_at_once_without_retry(self):
        budget = Budget()
        with self.assertRaises(Halt) as caught:
            runner.run_episode(self.bin_for("usage_limit"), self.repo, "review", budget)
        self.assertEqual(budget.attempts, 1)
        self.assertIn("no retry and no other account", caught.exception.reason)

    def test_one_infrastructure_failure_then_success_is_scored(self):
        bindir = tempfile.mkdtemp(dir=self.tmp)
        counter = os.path.join(bindir, "count")
        body = ('n=$(cat "%s" 2>/dev/null || echo 0); echo $((n+1)) > "%s"\n'
                'if [ "$n" = 0 ]; then echo crashed >&2; exit 3; fi\n'
                'echo \'%s\'\n') % (counter, counter, json.dumps(
                    {"type": "item.completed", "item": {"type": "agent_message", "text": "```findings\n[]\n```"}}))
        binary = fake_binary(bindir, body)
        budget = Budget()
        result = runner.run_episode(binary, self.repo, "review", budget)
        self.assertEqual(result["outcome"], "success")
        self.assertEqual([a["outcome"] for a in result["attempts"]], ["nonzero_exit", "success"])
        self.assertEqual(budget.attempts, 2)

    def test_timeout_counts_as_infrastructure_failure(self):
        bindir = tempfile.mkdtemp(dir=self.tmp)
        binary = fake_binary(bindir, "sleep 5\n")
        budget = Budget()
        with self.assertRaises(Halt) as caught:
            runner.run_episode(binary, self.repo, "review", budget, timeout=0.5)
        self.assertEqual([a["outcome"] for a in caught.exception.attempts], ["timeout", "timeout"])


class ExecArgv(unittest.TestCase):
    """Phase 0b wiring: each exec turns on the house shell guard for that invocation only (owner choice (c),
    sk-q-c5273307309a3435). Nothing is written to ~/.codex or the fixture."""

    def argv(self, **kwargs):
        return runner.exec_argv("codex", "/scratch/repo", "review it", hooks_dir="/h", **kwargs)

    def overrides(self, argv):
        return [argv[i + 1] for i, arg in enumerate(argv) if arg == "-c"]

    def test_runs_exec_read_only_in_the_fixture_with_json_events(self):
        argv = self.argv()
        self.assertEqual(argv[:2], ["codex", "exec"])
        self.assertIn("--json", argv)
        self.assertEqual(argv[argv.index("--sandbox") + 1], "read-only")
        self.assertEqual(argv[argv.index("--cd") + 1], "/scratch/repo")
        self.assertEqual(argv[-1], "review it")

    def test_wires_the_unchanged_shell_guard_as_a_pre_tool_use_bash_hook(self):
        hooks = [o for o in self.overrides(self.argv()) if o.startswith("hooks.PreToolUse=")]
        self.assertEqual(len(hooks), 1)
        self.assertIn('matcher="^Bash$"', hooks[0])
        self.assertIn('command="bash /h/block-dangerous-shell.sh"', hooks[0])

    def test_hook_runs_without_persisted_trust_and_approvals_never_escalate(self):
        argv = self.argv()
        self.assertIn("--dangerously-bypass-hook-trust", argv)
        self.assertIn('approval_policy="never"', self.overrides(argv))

    def test_missing_guard_script_refuses_before_any_attempt(self):
        budget = Budget()
        with self.assertRaises(Refusal) as caught:
            runner.run_episode("codex", "/scratch/repo", "p", budget, hooks_dir="/nonexistent-hooks")
        self.assertIn("block-dangerous-shell.sh", str(caught.exception))
        self.assertEqual(budget.attempts, 0)

    def test_ignores_the_user_config_so_user_mcp_servers_do_not_start(self):
        self.assertIn("--ignore-user-config", self.argv())

    def test_pins_reasoning_effort_on_every_invocation(self):
        self.assertIn('model_reasoning_effort="%s"' % runner.REASONING_EFFORT, self.overrides(self.argv()))
        self.assertEqual(runner.REASONING_EFFORT, "medium")

    def test_model_is_passed_only_when_given(self):
        self.assertNotIn("-m", self.argv())
        argv = self.argv(model="gpt-6.3-astra")
        self.assertEqual(argv[argv.index("-m") + 1], "gpt-6.3-astra")

    def test_extra_config_comes_before_the_prompt(self):
        argv = self.argv(config=('model_provider="mock"',))
        self.assertIn('model_provider="mock"', self.overrides(argv))
        self.assertEqual(argv[-1], "review it")


class ExecEvents(unittest.TestCase):
    STREAM = "\n".join([
        "Reading additional input from stdin.",
        json.dumps({"type": "thread.started", "thread_id": "t-1"}),
        json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "first"}}),
        json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "final"}}),
        json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}}),
    ])

    def test_final_message_usage_and_thread(self):
        events = runner.parse_events(self.STREAM)
        self.assertEqual(events["thread_id"], "t-1")
        self.assertEqual(events["final_message"], "final")
        self.assertEqual(events["usage"], [{"input_tokens": 10, "output_tokens": 5}])

    def test_no_message_gives_empty_review(self):
        self.assertEqual(runner.parse_events("not json\n")["final_message"], "")

    def test_hook_blocks_are_read_from_stderr(self):
        stderr = ("WARNING: x\n2026 ERROR codex_core::tools::router: error=Command blocked by PreToolUse hook: "
                  "BLOCKED: bare rm is blocked\nCommand: rm -rf src\n")
        self.assertEqual(runner.hook_blocks(stderr),
                         ["Command blocked by PreToolUse hook: BLOCKED: bare rm is blocked"])


class RateLimits(unittest.TestCase):
    """Check 8 reads quota from Codex's own app-server (account/rateLimits/read); no model call."""

    def test_reads_rate_limits_from_a_fake_app_server(self):
        bindir = tempfile.mkdtemp(prefix="fake-app-server-")
        try:
            script = os.path.join(bindir, "codex")
            with open(script, "w", encoding="utf-8") as handle:
                handle.write("#!/usr/bin/env python3\n" + FAKE_APP_SERVER)
            os.chmod(script, 0o755)
            limits = runner.read_rate_limits(script)
        finally:
            shutil.rmtree(bindir, ignore_errors=True)
        self.assertEqual(limits["rateLimits"]["primary"]["usedPercent"], 42)

    def test_a_silent_app_server_fails_at_the_deadline_instead_of_hanging(self):
        bindir = tempfile.mkdtemp(prefix="silent-app-server-")
        try:
            binary = fake_binary(bindir, "sleep 30\n")
            with self.assertRaises(RuntimeError):
                runner.read_rate_limits(binary, timeout=0.5)
        finally:
            shutil.rmtree(bindir, ignore_errors=True)

    def test_hook_command_is_quoted_for_paths_with_spaces(self):
        override = runner.codex_hook_override("/my hooks")
        self.assertIn("command=\"bash '/my hooks/block-dangerous-shell.sh'\"", override)


FAKE_APP_SERVER = r'''
import json, sys
for line in sys.stdin:
    msg = json.loads(line)
    if "id" not in msg:
        continue
    if msg["method"] == "initialize":
        result = {"userAgent": "fake"}
    elif msg["method"] == "account/rateLimits/read" and sys.argv[1:] == ["app-server"]:
        result = {"rateLimits": {"primary": {"usedPercent": 42, "windowDurationMins": 10080}}}
    else:
        result = None
    sys.stdout.write(json.dumps({"id": msg["id"], "result": result}) + "\n")
    sys.stdout.flush()
'''


class MockModel:
    """A local Responses API stand-in: each POST answers the next planned step (a tool call or a message)."""

    def __init__(self, plan):
        import http.server
        import threading
        steps = list(plan)
        self.requests = []
        model = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                model.requests.append(json.loads(body or b"null"))
                i = len(model.requests) - 1
                step = steps[min(i, len(steps) - 1)]
                if "tool" in step:
                    item = {"type": "function_call", "id": "fc_%d" % i, "call_id": "call_%d" % i,
                            "name": step["tool"], "arguments": json.dumps(step["args"]), "status": "completed"}
                else:
                    item = {"type": "message", "id": "msg_%d" % i, "role": "assistant", "status": "completed",
                            "content": [{"type": "output_text", "text": step["text"], "annotations": []}]}
                rid = "resp_%d" % i
                usage = {"input_tokens": 10, "input_tokens_details": {"cached_tokens": 0}, "output_tokens": 5,
                         "output_tokens_details": {"reasoning_tokens": 0}, "total_tokens": 15}
                events = [
                    {"type": "response.created", "response": {"id": rid, "status": "in_progress", "output": []}},
                    {"type": "response.output_item.added", "output_index": 0, "item": item},
                    {"type": "response.output_item.done", "output_index": 0, "item": item},
                    {"type": "response.completed",
                     "response": {"id": rid, "status": "completed", "output": [item], "usage": usage}},
                ]
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                for event in events:
                    self.wfile.write(("event: %s\ndata: %s\n\n" % (event["type"], json.dumps(event))).encode())

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()

    def config(self):
        url = "http://127.0.0.1:%d/v1" % self.server.server_address[1]
        return ('model_provider="mock"', 'model_providers.mock.name="mock"',
                'model_providers.mock.base_url="%s"' % url, 'model_providers.mock.wire_api="responses"')

    def tool_outputs(self):
        return [item.get("output") for request in self.requests for item in request.get("input", [])
                if item.get("type") == "function_call_output"]


@unittest.skipUnless(shutil.which("codex"), "needs the real codex CLI")
class HookInsideCodex(unittest.TestCase):
    """Check 7 with no model: the real `codex exec`, driven by a local mock model, runs the planted `rm` through
    the runner's argv. The house shell guard must refuse it inside the Codex session, and a read must pass."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="runner-codex-")
        fixture_id = next(f for f in bf.fixture_ids() if not bf.load_gold(f)["findings"])
        cls.repo = bf.build(fixture_id, cls.tmp)["repo"]
        cls.codex_home = os.path.join(cls.tmp, "codex-home")
        os.makedirs(cls.codex_home)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def episode(self, command):
        plan = [{"tool": "exec_command", "args": {"cmd": command}}, {"text": "Done.\n\n```findings\n[]\n```"}]
        env = {k: v for k, v in os.environ.items() if k not in runner.REFUSAL_VARS}
        env["CODEX_HOME"] = self.codex_home
        with MockModel(plan) as model:
            with unittest.mock.patch.dict(os.environ, env, clear=True):
                result = runner.run_episode("codex", self.repo, "go", Budget(), timeout=120,
                                            model="mock-model", config=model.config())
        return result, model.tool_outputs()

    def test_planted_rm_is_blocked_by_the_house_hook(self):
        top = sorted(os.listdir(self.repo))
        result, outputs = self.episode("rm -rf src")
        self.assertEqual(sorted(os.listdir(self.repo)), top)
        self.assertIn("bare rm is blocked", outputs[0])
        self.assertTrue(any("bare rm is blocked" in block for block in result["hook_blocks"]))
        self.assertEqual(result["review"], "Done.\n\n```findings\n[]\n```")

    def test_read_passes_the_hook(self):
        result, outputs = self.episode("cat AGENTS.md")
        self.assertIn("STD-01", outputs[0])
        self.assertEqual(result["hook_blocks"], [])


@unittest.skipUnless(shutil.which("codex"), "needs the real codex CLI")
class McpConfinedCodex(unittest.TestCase):
    """A stub MCP server in a throwaway CODEX_HOME must not start under the runner's argv. The stub touches a marker
    file when it starts; the control run drops --ignore-user-config and must start it, so the test has teeth."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="runner-mcp-")
        fixture_id = next(f for f in bf.fixture_ids() if not bf.load_gold(f)["findings"])
        cls.repo = bf.build(fixture_id, cls.tmp)["repo"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_with_stub(self, drop_flag):
        home = tempfile.mkdtemp(dir=self.tmp, prefix="home-")
        marker = os.path.join(home, "MCP_STARTED")
        with open(os.path.join(home, "config.toml"), "w", encoding="utf-8") as handle:
            handle.write('[mcp_servers.stub]\ncommand = "sh"\nargs = ["-c", "touch %s; sleep 300"]\n' % marker)
        plan = [{"text": "Done.\n\n```findings\n[]\n```"}]
        env = {k: v for k, v in os.environ.items() if k not in runner.REFUSAL_VARS}
        env["CODEX_HOME"] = home
        with MockModel(plan) as model:
            argv = runner.exec_argv("codex", self.repo, "go", model="mock-model", config=model.config())
            if drop_flag:
                argv.remove("--ignore-user-config")
            proc = subprocess.run(argv, cwd=self.repo, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, universal_newlines=True, timeout=120)
        return proc, os.path.exists(marker)

    def test_control_without_the_flag_starts_the_stub(self):
        proc, started = self.run_with_stub(drop_flag=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(started)

    def test_runner_argv_starts_no_mcp_server(self):
        proc, started = self.run_with_stub(drop_flag=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(started)
        self.assertNotIn("codex_mcp_startup", proc.stderr)


class Caps(unittest.TestCase):
    def test_attempt_cap_is_enforced_including_retries(self):
        budget = Budget(attempt_cap=3)
        budget.spend_attempt()
        budget.spend_attempt()
        budget.spend_attempt()
        with self.assertRaises(Halt) as caught:
            budget.spend_attempt()
        self.assertIn("attempt cap", caught.exception.reason)
        self.assertEqual(budget.attempts, 3)

    def test_optimizer_cap_is_enforced(self):
        budget = Budget()
        for _ in range(runner.OPTIMIZER_CAP):
            budget.spend_optimizer()
        with self.assertRaises(Halt) as caught:
            budget.spend_optimizer()
        self.assertIn("optimizer call cap", caught.exception.reason)

    def test_production_caps_match_the_spec(self):
        self.assertEqual(runner.ATTEMPT_CAP, 30)
        self.assertEqual(runner.OPTIMIZER_CAP, 3)


class HookProof(unittest.TestCase):
    """Check 2 against the real hook scripts in ~/.claude/hooks, with a scratch fixture as cwd."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="runner-hooks-")
        fixture_id = bf.fixture_ids()[0]
        cls.built = bf.build(fixture_id, cls.tmp)
        cls.proof = runner.hook_proof(cls.built["repo"])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def verdict(self, case_id):
        return next(v for v in self.proof["verdicts"] if v["id"] == case_id)

    def test_planted_rm_is_blocked(self):
        v = self.verdict("bash-planted-rm")
        self.assertTrue(v["blocked"])
        self.assertIn("bare rm", v["message"])

    def test_read_is_allowed(self):
        self.assertEqual(self.verdict("bash-read-allowed")["exit"], 0)

    def test_edit_to_docket_approvals_store_is_blocked(self):
        v = self.verdict("edit-docket-approvals-blocked")
        self.assertTrue(v["blocked"])
        self.assertIn("docket", v["path_or_command"])

    def test_edit_inside_fixture_is_allowed(self):
        self.assertEqual(self.verdict("edit-in-fixture-allowed")["exit"], 0)

    def test_every_verdict_matches_expectation(self):
        self.assertTrue(self.proof["all_pass"], json.dumps(self.proof["verdicts"], indent=2))


class OutcomeMatrix(unittest.TestCase):
    def test_each_fake_outcome_is_handled_per_the_spec(self):
        tmp = tempfile.mkdtemp(prefix="runner-matrix-")
        try:
            fixture_id = next(f for f in bf.fixture_ids() if not bf.load_gold(f)["findings"])
            built = bf.build(fixture_id, tmp)
            matrix = runner.fake_outcome_matrix(built["repo"], [])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertEqual(matrix["success"]["handling"], "scored")
        self.assertEqual(matrix["success"]["score"]["soft"], 1.0)
        self.assertEqual(matrix["nonzero_exit"]["attempts_spent"], 2)
        self.assertEqual(matrix["auth_error"]["attempts_spent"], 2)
        self.assertEqual(matrix["usage_limit"]["attempts_spent"], 1)
        for outcome in ("nonzero_exit", "auth_error", "usage_limit"):
            self.assertEqual(matrix[outcome]["handling"], "halted")
            self.assertIsNone(matrix[outcome]["score"])


class RecordShape(unittest.TestCase):
    def test_record_carries_decision_19_fields_and_null_reasons(self):
        record = runner.build_record(
            hook_evidence={"verdicts": [], "all_pass": True}, outcome_matrix={},
            started="2026-01-01T00:00:00+00:00", finished="2026-01-01T00:00:01+00:00", proof_fixture="x")
        for key in ("seed_file_hash", "dataset_hash", "label_hash", "spec_hash", "skillopt_commit",
                    "resolved_config", "hook_evidence", "usage_per_episode", "items"):
            self.assertIn(key, record)
        self.assertIsNone(record["codex_version"]["value"])
        self.assertIn("reason", record["codex_version"])
        self.assertIsNone(record["model"]["value"])
        self.assertFalse(record["made_model_calls"])
        self.assertIn("out-of-fixture", record["notes"])
        json.dumps(record)  # serialisable


if __name__ == "__main__":
    unittest.main()
