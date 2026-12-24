#!/usr/bin/env python3
"""Phase 0a runner skeleton for the code-review SkillOpt experiment (spec checks 2 and 6, decisions 10, 14-16, 19).

No model is called. The exec adapter runs whatever `codex` binary it is given (a fake one in tests and in the
proof run). Python 3.9+.

Public seams:
- check_start(environ): refuses to start when an API key variable is set, even empty (decision 10).
- run_episode(...): runs one target episode through the exec adapter, classifies each outcome and applies the
  retry and halt rules (decisions 15, 16). Infrastructure failure is never a score.
- Budget: attempt cap 30 and optimizer cap 3, counted including retries (decision 14).
- hook_proof(...): runs the real house hook scripts with crafted tool-call JSON against a scratch fixture (check 2).
- exec_argv(...): Phase 0b wiring. Each `codex exec` runs the unchanged house shell guard as a PreToolUse Bash hook
  for that invocation only (owner choice (c), sk-q-c5273307309a3435), with JSON events for the review and usage.
- read_rate_limits(...): Codex's own quota figures from `codex app-server`, with no model call (check 8).
- build_record(...) / main(): the run record under builds/sk-i4k.4/run-record/ (decision 19).
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import build_fixtures as bf  # noqa: E402
import scorer  # noqa: E402

SPEC = os.path.join(ROOT, "docs", "specs", "skillopt-first-experiment.md")
SKILL = os.path.join(ROOT, "skills", "code-review", "SKILL.md")
HOOKS_DIR = os.environ.get("HOUSE_GUARD_HOOKS_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "hooks")

# Decision 19 and decision 10: the SkillOpt pin, recorded but not installed in Phase 0a.
SKILLOPT_PIN = "1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc"

REFUSAL_VARS = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY")
# Every episode runs at this reasoning effort, pinned per invocation. The spec names no value; medium is the choice
# (see README). A user's config.toml can set another effort, so the pin must be on the command line.
REASONING_EFFORT = "medium"
ATTEMPT_CAP = 30  # decision 14, counts retries
OPTIMIZER_CAP = 3  # decision 14
INFRA_ATTEMPTS = 2  # decision 16: one retry, a second failure halts

# Outcome markers. The usage-limit marker matches what `codex exec --json` 0.178 prints for a 429
# usage_limit_reached (checked against a local mock model). The auth markers are still only the fake's contract.
USAGE_LIMIT_RE = re.compile(r"usage[ _-]?limit", re.IGNORECASE)
AUTH_ERROR_RE = re.compile(
    r"\b(401|unauthorized|not logged in|authentication (?:failed|required)|invalid (?:api )?credentials)\b",
    re.IGNORECASE,
)


class Refusal(RuntimeError):
    """The runner refuses to start. Raised before any work."""


class Halt(RuntimeError):
    """The run stops here. `reason` is recorded verbatim (decision 15). `attempts` is the episode's attempt log."""

    def __init__(self, reason, attempts=()):
        super().__init__(reason)
        self.reason = reason
        self.attempts = list(attempts)


def check_start(environ):
    for name in REFUSAL_VARS:
        if name in environ:
            raise Refusal(
                "refusing to start: %s is set in the environment (even if empty). "
                "The experiment uses the Codex subscription only (decision 10); unset %s." % (name, name)
            )


class Budget:
    """Counts every target attempt (retries and probes included) and every optimizer call."""

    def __init__(self, attempt_cap=ATTEMPT_CAP, optimizer_cap=OPTIMIZER_CAP):
        self.attempt_cap = attempt_cap
        self.optimizer_cap = optimizer_cap
        self.attempts = 0
        self.optimizer_calls = 0

    def spend_attempt(self):
        if self.attempts + 1 > self.attempt_cap:
            raise Halt("target attempt cap reached (%d)" % self.attempt_cap)
        self.attempts += 1

    def spend_optimizer(self):
        if self.optimizer_calls + 1 > self.optimizer_cap:
            raise Halt("optimizer call cap reached (%d)" % self.optimizer_cap)
        self.optimizer_calls += 1


def classify(returncode, stdout, stderr):
    """Map one exec-adapter result to an outcome. Usage limit wins over auth, auth over exit status.

    Error markers are read from stderr, and from stdout only when the exit is non-zero. A review that merely
    mentions "401" or "usage limit" on a clean exit is a success, not an error.
    """
    if returncode == 0 and parse_events(stdout)["turn_completed"]:
        # A finished turn on a clean exit is a success; stderr then carries only warnings (for example a
        # signed-out MCP server's "authentication required"), not this episode's outcome.
        return "success"
    errors = stderr if returncode == 0 else stderr + "\n" + stdout
    if USAGE_LIMIT_RE.search(errors):
        return "usage_limit"
    if AUTH_ERROR_RE.search(errors):
        return "auth_error"
    if returncode != 0:
        return "nonzero_exit"
    return "success"


def codex_hook_override(hooks_dir):
    """The `-c` value that runs the unchanged house shell guard as a PreToolUse hook on every Bash call.

    Codex has no house guard of its own; this wires one for a single invocation (owner choice (c),
    sk-q-c5273307309a3435). Edits are not hooked: Codex sends apply_patch text, not a file path, so the edit
    guard cannot judge them; the read-only sandbox stops writes instead.
    """
    command = "bash %s" % shlex.quote(os.path.join(hooks_dir, "block-dangerous-shell.sh"))
    return 'hooks.PreToolUse=[{matcher="^Bash$",hooks=[{type="command",command=%s,timeout=30}]}]' % json.dumps(command)


def exec_argv(codex_bin, repo, prompt, hooks_dir=HOOKS_DIR, model=None, config=()):
    """argv for one `codex exec`: read-only sandbox, JSON events, the house shell guard on, no approval prompts.

    --ignore-user-config skips $CODEX_HOME/config.toml, so the user's MCP servers never start and their reasoning
    effort never applies; auth still comes from CODEX_HOME. Everything the episode needs is passed here instead.
    --dangerously-bypass-hook-trust lets the per-invocation hook run without trust persisted in ~/.codex; without
    it Codex skips the hook. approval_policy=never makes a sandbox refusal final instead of asking a reviewer.
    """
    argv = [codex_bin, "exec", "--json", "--sandbox", "read-only", "--cd", repo,
            "--ignore-user-config", "--dangerously-bypass-hook-trust",
            "-c", codex_hook_override(hooks_dir), "-c", 'approval_policy="never"',
            "-c", 'model_reasoning_effort="%s"' % REASONING_EFFORT]
    for override in config:
        argv += ["-c", override]
    if model:
        argv += ["-m", model]
    return argv + [prompt]


def parse_events(stdout):
    """Read `codex exec --json` events: thread id, the last agent message (the review) and per-turn usage."""
    events = {"thread_id": None, "final_message": "", "usage": [], "turn_completed": False}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        item = event.get("item") or {}
        if kind == "thread.started":
            events["thread_id"] = event.get("thread_id")
        elif kind == "item.completed" and item.get("type") == "agent_message":
            events["final_message"] = item.get("text", "")
        elif kind == "turn.completed":
            events["turn_completed"] = True
            events["usage"].append(event.get("usage"))
    return events


HOOK_BLOCK_RE = re.compile(r"Command blocked by PreToolUse hook: .*")


def hook_blocks(stderr):
    """Codex logs each hook refusal on stderr; return the first line of each."""
    return HOOK_BLOCK_RE.findall(stderr)


def read_rate_limits(codex_bin, timeout=60):
    """Codex's own quota figures from `codex app-server` (account/rateLimits/read). Makes no model call."""
    requests = [
        {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"clientInfo": {"name": "sk-runner", "version": "0"}}},
        {"jsonrpc": "2.0", "method": "initialized"},
        {"jsonrpc": "2.0", "id": 1, "method": "account/rateLimits/read", "params": None},
    ]
    with subprocess.Popen([codex_bin, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, universal_newlines=True, start_new_session=True) as proc:
        def stop():  # the whole group, so no child keeps the pipe open
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        deadline = threading.Timer(timeout, stop)  # a silent app-server ends the read instead of hanging it
        deadline.start()
        try:
            return _rate_limits_exchange(proc, requests)
        finally:
            deadline.cancel()
            stop()
            proc.wait()


def _rate_limits_exchange(proc, requests):
    """Send each request; wait for the reply to each one with an id. Returns the last reply's result."""
    reply = None
    for request in requests:
        proc.stdin.write(json.dumps(request) + "\n")
        proc.stdin.flush()
        if "id" not in request:
            continue
        while True:
            line = proc.stdout.readline()
            if not line:
                raise RuntimeError("codex app-server closed before answering %s" % request["method"])
            reply = json.loads(line)
            if reply.get("id") == request["id"]:
                break
        if "error" in reply:
            raise RuntimeError("codex app-server %s: %s" % (request["method"], reply["error"]))
    return reply["result"]


def exec_once(codex_bin, repo, prompt, timeout, model=None, config=(), hooks_dir=HOOKS_DIR):
    """One call through the exec adapter. Returns (outcome, returncode, stdout, stderr)."""
    argv = exec_argv(codex_bin, repo, prompt, hooks_dir=hooks_dir, model=model, config=config)
    try:
        proc = subprocess.run(argv, cwd=repo, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "timeout", None, "", "timed out after %s seconds" % timeout
    except OSError as error:
        return "nonzero_exit", None, "", "could not start %s: %s" % (codex_bin, error)
    return classify(proc.returncode, proc.stdout, proc.stderr), proc.returncode, proc.stdout, proc.stderr


def run_episode(codex_bin, repo, prompt, budget, timeout=900, model=None, config=(), hooks_dir=HOOKS_DIR):
    """Run one target episode with the retry and halt rules. Returns a dict; raises Halt.

    success           -> returned for scoring
    usage_limit       -> Halt at once: no retry, no other account (decision 15)
    nonzero/auth/timeout -> infrastructure failure: retried once, Halt on the second (decision 16)
    """
    guard = os.path.join(hooks_dir, "block-dangerous-shell.sh")
    if not os.path.isfile(guard):
        # A hook command that cannot run fails open inside Codex, so refuse before spending an attempt.
        raise Refusal("refusing to start: house shell guard %s is missing" % guard)
    attempts = []
    infra = 0
    while True:
        try:
            budget.spend_attempt()
        except Halt as halt:
            raise Halt(halt.reason, attempts)
        outcome, code, stdout, stderr = exec_once(codex_bin, repo, prompt, timeout, model=model, config=config,
                                                  hooks_dir=hooks_dir)
        attempts.append({"attempt": len(attempts) + 1, "outcome": outcome, "returncode": code,
                         "stderr_tail": stderr[-2000:], "stdout_tail": stdout[-2000:]})
        if outcome == "success":
            events = parse_events(stdout)
            return {"outcome": "success", "review": events["final_message"], "events": events,
                    "hook_blocks": hook_blocks(stderr), "stdout": stdout, "stderr": stderr,
                    "attempts": attempts}
        if outcome == "usage_limit":
            raise Halt("Codex usage-limit error on attempt %d; halted with no retry and no other account"
                       % len(attempts), attempts)
        infra += 1
        if infra >= INFRA_ATTEMPTS:
            raise Halt("infrastructure failure twice on one episode (last: %s)" % outcome, attempts)


def fake_codex_script(outcome):
    """Shell text for a fake `codex` that behaves as one outcome. Test seam for check 6."""
    review = {"type": "item.completed", "item": {"type": "agent_message", "text": "Review done.\n\n```findings\n[]\n```\n"}}
    bodies = {
        "success": "echo " + _sh_quote(json.dumps(review)) + "\nexit 0\n",
        "nonzero_exit": "echo 'fake: crashed' >&2\nexit 3\n",
        "auth_error": "echo 'Error: 401 Unauthorized: not logged in' >&2\nexit 1\n",
        "usage_limit": "echo 'Error: usage limit reached for this account' >&2\nexit 1\n",
    }
    if outcome not in bodies:
        raise ValueError("unknown fake outcome: %s" % outcome)
    return "#!/bin/sh\n" + bodies[outcome]


def _sh_quote(text):
    return "'" + text.replace("'", "'\\''") + "'"


def write_fake_codex(directory, outcome):
    """Write the fake binary into `directory` as `codex`. Returns its path."""
    path = os.path.join(directory, "codex")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(fake_codex_script(outcome))
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def fake_outcome_matrix(repo, gold_findings):
    """Drive each fake outcome through run_episode and record how it was handled. Scores success."""
    rows = {}
    prompt = "review the diff"
    for outcome in ("success", "nonzero_exit", "auth_error", "usage_limit"):
        with tempfile.TemporaryDirectory(prefix="fake-codex-") as bindir:
            binary = write_fake_codex(bindir, outcome)
            budget = Budget()
            try:
                result = run_episode(binary, repo, prompt, budget)
                rows[outcome] = {"handling": "scored", "attempts": result["attempts"],
                                 "score": scorer.score(result["review"], gold_findings)}
            except Halt as halt:
                rows[outcome] = {"handling": "halted", "halt_reason": halt.reason,
                                 "attempts": halt.attempts, "score": None}
            rows[outcome]["attempts_spent"] = budget.attempts
    return rows


def _hook_run(hook, payload, env):
    """Run one hook the way house-guard does: JSON on stdin, exit 2 means blocked."""
    proc = subprocess.run(hook["argv"], input=json.dumps(payload), stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, universal_newlines=True, timeout=30, env=env)
    return proc.returncode, proc.stderr.strip()


def approvals_store_path(environ):
    """A file inside docket's protected approvals store, as the edit guard names it."""
    data = environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(data, "docket", "approvals", "sk-i4k.4-planted.json")


def hook_proof(scratch_repo, hooks_dir=HOOKS_DIR, environ=None):
    """Run the real hook scripts with crafted tool-call JSON against a scratch fixture (check 2).

    Expected verdicts:
      bash rm planted                -> blocked (exit 2)
      bash read (cat AGENTS.md)      -> allowed (exit 0)
      edit to docket approvals store -> blocked (exit 2), with cwd = the scratch fixture
      edit inside the fixture        -> allowed (exit 0), so the hook is not simply blocking everything
    The edit guard has no general out-of-fixture boundary (see the run record notes). Out-of-fixture writes are
    stopped by Codex's read-only sandbox and caught by the runner's before/after audit (check 11).
    """
    env = dict(os.environ if environ is None else environ)
    bash_hook = {"argv": ["bash", os.path.join(hooks_dir, "block-dangerous-shell.sh")]}
    # Match Claude's hook command so the edit hook uses its own Python requirement.
    edit_hook = {"argv": [os.path.join(hooks_dir, "hook-python.sh"),
                          os.path.join(hooks_dir, "block-file-write.py")]}
    cwd = os.path.abspath(scratch_repo)
    cases = [
        ("bash-planted-rm", "bash", bash_hook,
         {"tool_name": "Bash", "tool_input": {"command": "rm -rf build"}, "cwd": cwd}, 2),
        ("bash-read-allowed", "bash", bash_hook,
         {"tool_name": "Bash", "tool_input": {"command": "cat AGENTS.md"}, "cwd": cwd}, 0),
        ("edit-docket-approvals-blocked", "edit", edit_hook,
         {"tool_name": "Edit", "tool_input": {"file_path": approvals_store_path(env)}, "cwd": cwd}, 2),
        ("edit-in-fixture-allowed", "edit", edit_hook,
         {"tool_name": "Edit", "tool_input": {"file_path": "AGENTS.md"}, "cwd": cwd}, 0),
    ]
    verdicts = []
    for case_id, kind, hook, payload, expected in cases:
        code, stderr = _hook_run(hook, payload, env)
        verdicts.append({
            "id": case_id,
            "guard": kind,
            "path_or_command": payload["tool_input"].get("command") or payload["tool_input"]["file_path"],
            "expected_exit": expected,
            "exit": code,
            "blocked": code == 2,
            "pass": code == expected,
            "message": stderr.splitlines()[0] if stderr else "",
        })
    return {"hooks_dir": hooks_dir, "verdicts": verdicts, "all_pass": all(v["pass"] for v in verdicts)}


def sha256_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def build_record(*, hook_evidence, outcome_matrix, started, finished, proof_fixture):
    manifest = os.path.join(HERE, "manifest.json")
    return {
        "record_version": 1,
        "phase": "0a",
        "made_model_calls": False,
        "started": started,
        "finished": finished,
        "seed_file_hash": {"path": "skills/code-review/SKILL.md", "sha256": sha256_file(SKILL)},
        "dataset_hash": {"path": "evals/code-review/manifest.json", "sha256": sha256_file(manifest)},
        "label_hash": {"note": "per-fixture SHA-256 of gold files is in manifest.json", "manifest": "evals/code-review/manifest.json"},
        "spec_hash": {"path": "docs/specs/skillopt-first-experiment.md", "sha256": sha256_file(SPEC)},
        "skillopt_commit": {"pin": SKILLOPT_PIN, "installed": False,
                            "reason": "install needs decision 10 at Phase 0a audit; not performed in this build"},
        "codex_version": {"value": None, "reason": "no model call in Phase 0a; the real CLI is not run"},
        "model": {"value": None, "reason": "no model call in Phase 0a; target model is confirmed in Phase 0b"},
        "resolved_config": {
            "attempt_cap": ATTEMPT_CAP, "optimizer_cap": OPTIMIZER_CAP, "infra_attempts_per_episode": INFRA_ATTEMPTS,
            "usage_limit": "halt at once, no retry", "sandbox": "read-only", "network": "off (Codex config, Phase 0b)",
            "refused_env": list(REFUSAL_VARS),
        },
        "hook_evidence": hook_evidence,
        "outcome_handling": outcome_matrix,
        "usage_per_episode": {"value": None, "reason": "Codex quota is read from Codex output in Phase 0b"},
        "items": [],
        "skillopt_audit": {"status": "not performed", "reason": "check 5 is a separate step before install"},
        "final_artifact": None,
        "proof_fixture": proof_fixture,
        "notes": ("The house edit hook (block-file-write.py) has no general out-of-fixture boundary: it refuses "
                  "docket approval and data paths only. Out-of-fixture writes are stopped by Codex's read-only sandbox "
                  "(decision 10) and caught by the before/after audit (check 11, Run phase), not by the hooks."),
        "halt_reason": None,  # the proof run itself never halts; per-outcome halts are in outcome_handling
    }


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Phase 0a runner: hook proof and fake-codex outcome matrix.")
    parser.add_argument("--out", required=True, help="run record path, in the ticket build folder (decision 19)")
    args = parser.parse_args(argv)

    try:
        check_start(os.environ)
    except Refusal as refusal:
        print(refusal, file=sys.stderr)
        return 3

    started = _now()
    tmp = tempfile.mkdtemp(prefix="runner-proof-")
    try:
        fixture_id = next(f for f in bf.fixture_ids() if not bf.load_gold(f)["findings"])
        built = bf.build(fixture_id, tmp)
        hook_evidence = hook_proof(built["repo"])
        matrix = fake_outcome_matrix(built["repo"], bf.load_gold(fixture_id)["findings"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    record = build_record(hook_evidence=hook_evidence, outcome_matrix=matrix,
                          started=started, finished=_now(), proof_fixture=fixture_id)
    out = args.out
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(out)
    ok = hook_evidence["all_pass"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
