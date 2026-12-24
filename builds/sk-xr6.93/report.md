# sk-xr6.93 report: Codex CLI as a dispatch harness

Status: complete for the brief's Done-when list. Two items are open and need a decision (see Open). Not a `Small` build.

HEAD: `8c9924da489149b1769d38a9f3dc4e66dd429ee1` on `feat/sk-xr6.93-codex-harness` (base `4b67e32`).

## What changed

Commits:
- `535906f` feat(sk-xr6.93): add the Codex house hook adapter — `pi/house-guard/codex-hook.py` (new, executable).
- `9b64ded` feat(sk-xr6.93): run builds in Codex CLI as a dispatch harness — `launch.py`, `model_fallback.py`, `loop_record.py`, `scripts/check_factory.py`, `test_launch.py`, new `test_codex_harness.py`, `models.md`, `launch.md`.
- `8c9924d` test(sk-xr6.93): apply_patch test without the shared docket hook.

Design as built:
- Spec `codex:<model>`, harness `codex`. `codex_command` builds `codex [guard -c…] --model M --sandbox workspace-write --ask-for-approval never --cd TREE [--add-dir MAIN/.git] [--add-dir MAIN/builds] [-c model_reasoning_effort=…] ARGS`. Resume is `… resume <session-id> [continuation]`.
- Harness branches are separate, as with `claude` and `agy`. Start, restart, resume (fix rounds and fallback use `resume_session`), and factory workers (`launch_worker`) each call `install_codex_guard`.
- **Guard.** The house hook runs as a session-only `-c hooks.PreToolUse` with matcher `^(Bash|apply_patch)$`. Bash goes through the unchanged `block-dangerous-shell.sh` and `block-sensitive-commit.sh`, via `agy-hook.py`'s functions. apply_patch runs `docket-owner.py` on every path the patch names. A refusal exits 2 with the reason on stderr. Unknown tools and bad input are refused too, so the hook never fails open.
- **Trust, without a bypass and without writing `~/.codex`.** `install_codex_guard` asks `codex app-server` for `hooks/list` (with a temporary `CODEX_HOME`). It takes the hook's `currentHash`, passes `-c hooks.state={…trusted_hash…}` and `-c projects={<worktree>={trust_level="trusted"}}`, and asks again. The launch is refused unless Codex reports exactly one house hook with `source: sessionFlags` and `trustStatus: trusted`. `--dangerously-bypass-hook-trust` and `--dangerously-bypass-approvals-and-sandbox` are not used.
- Codex entries are not in the factory fallback list. `check_provider` and `loop_record.check_model` validate against `codex debug models` (no model call).
- Session id for resume comes from the newest `~/.codex/sessions/**/rollout-*.jsonl` whose `session_meta.cwd` is the worktree (read only).

## Evidence

Tests (all run from `skills/dispatch/scripts`):
- `test_launch -k codex -k claude -k agy`: 37 OK at the review point. Covers restart (`Restart harness: codex`, guard flags, `--cwd`, `herdr.space`), a launch refused when Codex lists no hook (`lists 0 house hooks`) and when it does not trust it (`did not trust the house hook (modified)`), the factory worker command with `model_reasoning_effort="medium"`, and resume finding the session id from a rollout file.
- `test_codex_harness` (15 OK under 3.9 and system Python): command shape; resume with a continuation (fix round through `resume_session`, Herdr calls mocked); session lookup (newest, cwd filter, malformed rejected); the real shell guard refusing `rm -rf` and passing `git status`; unknown tools and bad input refused; `apply_patch` checks every named path and refuses when one is refused; codex fallback spec parsing and listing; `/compact` sent as a message to a codex terminal.
- `scripts/check.py`: OK (68 skills, 0 errors).

Live probe (scratch worktree `/tmp/claude-1000/s/708250725704/scratchpad/probe-wt`, branch `probe-codex`, label `ticket=sk-xr6.93 scratch=1`, terminal `t7rd`, no prompt sent):
- `codex` started with the exact argv from `codex_command` plus the trust overrides. `hc get`: `status.app: codex`, `state: idle`, `turn: 0`. The footer shows `GPT-6-Luna medium · <worktree>`.
- No folder-trust prompt appeared.
- A startup promo ("Your 2026 Codex Recap") was dismissed with Esc.
- Warnings view (4): `-c` deprecated for `model_reasoning_effort`; `-c` overrides require embedded mode; MCP `linear` needs OAuth and `tidewave` is down. The last two come from the owner's `~/.codex` MCP config. No hook error.
- `/hooks` view (only arrow keys and Esc; no toggle): PreToolUse installed 3, active 3. Two are the owner's `~/.codex/hooks.json` Bash guards (user config, Trusted). The third is the house hook: Source "Session flags", Matcher `^(Bash|apply_patch)$`, Command `…/pi/house-guard/codex-hook.py`, Timeout 30s, Trust **Trusted**.
- `hc kill t7rd`: finished, signal 1 (terminal `t7rd` is mine and is stopped).
- Not shown by the probe: a blocked action. That needs a model turn, which the brief excluded.

Closeout gate at `8c9924d` (terminal `t7ry`, run from `~/dev/utils/skills`, `TMPDIR=/var/tmp`):
```
closeout.py gate sk-xr6.93 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```
Result: `check_gate sk-xr6.93: ok`, `gates feat/sk-xr6.93-codex-harness: ok`.

An earlier gate run at `9b64ded` failed on the 3.9 suite (see review finding 3). It is fixed in `8c9924d`. Its log is `builds/sk-xr6.93/gate-fail-1.log`.

## Review findings (code-review: Standards, Spec, Risk; run in this session)

Standards
- Fixed: `codex_command` first passed `--add-dir <whole main checkout>`, so a build could write anywhere in the main checkout. It now adds only `MAIN/.git` and `MAIN/builds` (when they exist). Tests updated.
- Fixed: `codex_house_hooks` ran the app server with the owner's `CODEX_HOME`. It now uses a temporary one, so the launch check does not write `~/.codex`.
- Open (minor): `codex_house_hooks` and `install_codex_guard` run a subprocess per launch (two app-server spawns, about 1 s each). Accepted for correctness.

Spec (brief)
- Met: start, restart, resume, fix round, factory worker each build the expected `codex` command with the guard; refusal when the guard cannot be installed or trusted; session id found for resume; `-k agy` and `-k claude` pass.
- Deviation to confirm: the brief says "guard installed per build worktree". The guard is a session-only `-c` override, not a file in the worktree. A file there could be edited by the build (the same weakness `sk-mav` noted for agy). The session flag is per build and per worktree, and it leaves `~/.codex` alone. Please confirm this is acceptable.
- Not done (out of the Done-when list): Codex usage-limit detection in `fallback`. Stopped-build recovery for `codex` (`resume`'s `stopped build` guard refuses codex like claude). `launch.py model show` lists `codex:` entries; it does not list `claude:` (unchanged, pre-existing).

Risk
- Persistence and shared config: no new files under `~/.codex`, the worktree or `~/.claude`. The check uses a temp `CODEX_HOME`. Codex's own startup rewrote `~/.codex/config.toml` at 21:02:27 (the probe's start); its content has no probe entries. I could not tell whether that write came from the probe session itself or from a check that ran at the same moment; I can't verify which from here.
- Wire format and external key: the hook trust key `/<session-flags>/config.toml:pre_tool_use:0:0` and the `hooks.state` shape come from Codex 0.179 internals. A Codex upgrade changes them. The launch then refuses (fail closed), which is the intended failure.
- Public API: a new `codex:` spec and `codex` in `RUNNER_REASONING` (levels `low, medium, high, xhigh, max`, the set every catalog model supports).

## Open (needs a decision or a probe)

1. **Factory workers run in the main checkout.** `launch_worker` runs in the main checkout, so `codex_command` sets `--cd MAIN`. The session trust override names that path, and Claude's rule refuses to record trust for a main checkout (owner answer sk-q-c504017e06f09b25). agy workers already trust their main-checkout tree. Options: (a) drop the `projects` override for main checkouts and accept a trust prompt for workers; (b) keep it and record the decision. I recommend (a) plus an owner answer. Not changed here.
2. **apply_patch payload is unverified live.** I believe Codex sends `tool_name: "apply_patch"` with `tool_input.command` holding the patch text. Only a model turn can confirm that. Until then, a patch with no recognised paths is refused (fail closed), so a wrong guess stalls the build and does not let it through. A one-turn probe on a scratch repo needs the owner's approval, since it spends Codex quota.
3. **Network.** `workspace-write` keeps network off. A build that needs `gh`, `mix deps` or other network calls will fail. Not checked.
4. **Pre-existing, outside this repo.** `~/.claude/hooks/docket-owner.py` line 640 is a syntax error under Python 3.9 (`docket-owner.py` in the `uv --python 3.9` gate). It does not affect Python 3.14 (the shebang Codex and the house hooks use). It breaks the 3.9 check of the apply_patch path through the real hook. Reported, not fixed (not in this repo).

## Remaining work

- Owner decision on open items 1 and 2 (and the guard-location deviation).
- Fallback (usage-limit) support for `codex:` builds, if wanted.
- A real `launch.py go` or `restart` of a codex build, which this probe did not run.

## Try it

Not user-facing (the brief says nothing a user sees changes). No preview or walkthrough. The probe's scratch worktree is at `/tmp/claude-1000/s/708250725704/scratchpad/probe-wt` (branch `probe-codex`) and can be removed with `git worktree remove`.
