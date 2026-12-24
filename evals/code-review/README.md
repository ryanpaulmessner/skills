# Code-review fixtures and scorer (SkillOpt Phase 0a)

Twelve seeded code-review fixtures, frozen gold labels, and a deterministic scorer. No model is involved.
Spec: `docs/specs/skillopt-first-experiment.md` (decisions 2–7, acceptance checks 1, 3, 4).

## Layout

- `fixtures/<id>/` — `fixture.json` (split, bug family, clean control, delete list), `base/` and `head/` (the files the commit adds or changes). Three splits of four: `train`, `selection`, `test`. Each split has one Standards, one Spec, one Risk seeded fixture and one clean control.
- `common/` — `AGENTS.md` (standards with stable rule IDs STD-01…04) and `request.txt`. Copied into every fixture.
- `gold/<id>.json` — gold findings. Never copied into a generated repository.
- `build_fixtures.py` — builds each fixture as a git repo in a directory you name. Base and head commits have fixed metadata, so SHAs are stable. The skill's `references/` is copied in.
- `manifest.json` — frozen SHA-256 of each fixture's source and gold file, and the base and head SHAs.
- `scorer.py` — `score(review_text, labels)` and `split_mean(scores)`.

## Findings block (output contract, decision 5)

A review ends with a fenced block whose info string is `findings`. Its body is a JSON list, one object per finding, with `axis` (`standards`, `spec` or `risk`), `rule`, `file` and `lines` (`"12"` or `"12-18"`). `[]` means no findings. A missing or unparsable block scores 0 as a format failure.

## Gates

    python3 scripts/check.py
    python3 -m unittest discover -s evals/code-review
    uv run --python 3.9 --no-project python -m unittest discover -s evals/code-review

The eval supports Python 3.9 and later. HookProof uses the installed hooks' own Python launcher.

## Fixture commands

    python3 evals/code-review/build_fixtures.py --out <dir>   # build all twelve for inspection
    python3 evals/code-review/build_fixtures.py --freeze      # rewrite manifest.json

`--freeze` changes the frozen hashes. Run it only before a seed run. After a seed run starts, a change to a fixture, label, or `references/` is a new run.

## Runner skeleton (Phase 0a, `runner.py`)

No model is called. `runner.py` holds the checks the first run depends on (spec checks 2 and 6):

- `check_start` refuses to start when `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set, even empty (decision 10).
- `run_episode` drives the exec adapter. Success is scored. A usage-limit error halts at once. A non-zero exit, auth error or timeout is retried once, and a second failure halts. Infrastructure failure is never a score (decisions 15, 16).
- `Budget` counts every target attempt, retries included, against 30, and every optimizer call against 3 (decision 14).
- `hook_proof` runs the real `~/.claude/hooks` scripts with tool-call JSON against a scratch fixture. A planted `rm` and an edit to the docket approvals store are blocked. A `cat` and an edit inside the fixture are allowed. The edit guard has no general out-of-fixture boundary; out-of-fixture writes are stopped by Codex's read-only sandbox and caught by the before/after audit (check 11).

The auth markers (`401`, `not logged in`, and so on) are the fake binary's contract. The usage-limit marker matches what `codex exec --json` prints for a 429 `usage_limit_reached`.

## Phase 0b wiring (`exec_argv`)

Each `codex exec` the runner starts is confined to that call and does not read the user's Codex config:

- `--ignore-user-config` skips `$CODEX_HOME/config.toml`, so the user's MCP servers do not start. Auth still comes from `CODEX_HOME`. This is the per-call switch Codex offers; no scratch `CODEX_HOME` is needed. `test_runner.py` (`McpConfinedCodex`) checks it with a stub MCP entry in a throwaway `CODEX_HOME`.
- `-c model_reasoning_effort="medium"` pins reasoning effort on every call (`REASONING_EFFORT`). The spec names no value, so `medium` is the choice; a user's config.toml can set another effort, which is why the pin is on the command line.

Codex has no house guard of its own. Each `codex exec` the runner starts turns one on for that call only:

- `-c hooks.PreToolUse=[...]` runs the unchanged `~/.claude/hooks/block-dangerous-shell.sh` on every Bash call (matcher `^Bash$`).
- `--dangerously-bypass-hook-trust` lets that hook run without trust stored in `~/.codex`. Without it Codex skips the hook.
- `-c approval_policy="never"` makes a sandbox refusal final instead of asking a reviewer.
- `--json`: a clean exit with `turn.completed` is a success, whatever stderr says (user MCP servers log warnings such as `authentication required` there). The review is the last `agent_message`. Per-turn token usage comes from `turn.completed`. Hook refusals are logged on stderr as `Command blocked by PreToolUse hook: ...`.

Edits are not hooked: Codex sends `apply_patch` text, not a file path, so the edit guard cannot judge them. The read-only sandbox stops writes instead. Nothing is written to `~/.codex` or the fixture.

`read_rate_limits` asks `codex app-server` for `account/rateLimits/read`: the weekly window's `usedPercent`, with no model call.

`HookInsideCodex` in `test_runner.py` runs the real `codex exec` against a local mock model that asks for `rm -rf src`, then `cat AGENTS.md`. The guard refuses the first and lets the second through. It runs without quota (skipped when `codex` is not on PATH).

Record (outside the repo, per decision 19; `--out` is required):

    python3 evals/code-review/runner.py --out <build-folder>/run-record/phase0a.json
