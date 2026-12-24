# Brief: sk-xr6.93

## This build
- Ticket: sk-xr6.93
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.93-codex-harness on feat/sk-xr6.93-codex-harness
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.93-codex-harness
- Base: 4b67e32cb50d101476d0ee8a0355a6c993f5305a
- Report: ~/dev/utils/skills/builds/sk-xr6.93/report.md
- Test-session model: google-ai-ultra/gemini-4-neon

## Goal
Builds can run in the Codex CLI, picked with a `codex:<model>` spec like any other harness. sk-xr6.92 (PR 350, merged) added `claude:<model>`; follow the shape it set. The Codex session must be guarded by the house hooks, and the launch must refuse if it can't be guarded, as agy does.


## Read first
- `docket show sk-xr6.93` in the main checkout.
- `AGENTS.md` in the worktree.
- The sk-xr6.92 change on main (`git log --oneline -8 -- skills/dispatch/scripts/launch.py`): `claude_command`, `claude_session_id`, `trust_claude_worktree`, the `claude` branches in `launch.py` (worker, start, resume, send_to_build), `model_fallback.py` (`parse`, `format_spec`, `valid`, `catalog`), `loop_record.check_model`, and `RUNNER_REASONING` in `scripts/check_factory.py`.
- The agy guard: `install_agy_guard`, `agy_guard_payload` in `launch.py`, and `pi/house-guard/agy-hook.py`.
- sk-i4k.6's notes on guarding `codex exec` with a PreToolUse Bash hook (`docket show sk-i4k.6`).
- `codex --help` and `codex exec --help` on this machine (Codex CLI 0.179.0): model, session-resume, approval and sandbox flags, and how hooks and per-project config are set.
- `skills/dispatch/models.md` → Billing and fallback.


## Tickets
sk-xr6.93

## Skills
- Use `tdd` at the `launch.py` CLI seam (`test_launch.py` stubs a binary per harness: add `codex`) and the `model_fallback` unit seam.
- First test red: `restart demo-1 --model codex:<model>` starts a `codex` command in the build's Herdr space and worktree and records `Restart harness: codex`.


## Decisions already made
- Spec `codex:<model>`, harness name `codex`.
- Permissions: never a bypass. Use Codex's own approval/sandbox mode that lets the house hooks review each shell command. If no mode lets hooks run with prompts off, stop and send a question naming the flags you found.
- Guard installed per build worktree only, never in `~/.codex` outside it. Refuse to launch unguarded.
- Codex entries are not added to the factory fallback list in this slice. The owner decides the order (sk-0kq.4).
- Keep the harness branches separate, the way the `claude` and `agy` ones are. Don't merge them into one generic harness function.


## Scope and boundaries
- **Allowed:**
  - `skills/dispatch/scripts/launch.py`, `model_fallback.py`, `loop_record.py`, their tests, and a new test module if needed
  - `scripts/check_factory.py`
  - `skills/dispatch/models.md`, `skills/dispatch/launch.md`
  - a Codex hook script under `pi/house-guard/` if the guard needs one
- **Off limits:** `factory/factory.yaml`; `~/.codex` and other user config; the foreman and docket repos.
- **Sibling work:** sk-xki is building in `loop_record.py` (typed events). sk-xr6.94 is building the Claude Code usage-limit fallback in `launch.py fallback`. Stay out of `fallback`'s `claude-code` branch.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal with `TMPDIR=/var/tmp`, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests:
  - start, restart, resume, a fix round and a factory worker each build the expected `codex` command with the guard installed in the worktree;
  - a launch refuses when the guard can't be installed;
  - the session id is found for resume;
  - `-k agy` and `-k claude` tests still pass.
- A live probe in a scratch worktree, `scratch=1` label, no prompt sent: the Codex session starts and loads the guard. Report what it showed.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.93 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.93-codex-harness. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
