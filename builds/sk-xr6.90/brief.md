# Brief: sk-xr6.90

## This build
- Ticket: sk-xr6.90
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.90-limit-cleared on fix/sk-xr6.90-limit-cleared
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.90-limit-cleared
- Base: 6bf2d4296d6d7597ceab3854a832d8de1e998051
- Report: ~/dev/utils/skills/builds/sk-xr6.90/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A Pi build stopped by a usage limit continues on the same model with one command, once the coordinator has run `launch.py reset-limit <model>`. Today `launch.py fallback` answers `no unlimited fallback; propose once: …`. It appears to re-mark the model from the old error on screen, so the foreman coordinator had to kill the terminal, `resume`, and send the continuation by hand (2026-12-23).


## Read first
- `docket show sk-xr6.90` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/models.md` → Billing and fallback ("Usage limit in a running build", "Stopped Pi build", "New launches, limit holds and limit resets").
- `skills/dispatch/scripts/launch.py`:
  - `fallback`: `guard`, the `switch` / `resume` / `mark` actions, `finished_pi_limit`
  - `resume`
  - `reset-limit`
- `skills/dispatch/scripts/model_fallback.py`: `update`, `limits`, `refusal`, `native_refusal`, `choose`.
- The fallback and resume tests in `test_launch.py`.


## Tickets
sk-xr6.90

## Skills
- Use `tdd` at the `launch.py` CLI seam with the existing fakes.
- First test red: a live Pi build showing a usage-limit error on M, after `reset-limit M`. The run is refused, or re-marks M, instead of continuing on M.


## Decisions already made
- The limit mark is the source of truth. When the build's current model M is **not** marked limited, `fallback` must not re-mark M from an old screen or session error. Instead it continues on M:
  - A live build gets the continuation sent after redeeming the matching slot (`resume`, per sk-xr6.74's redeem rules).
  - A finished build is reopened in the same session, as the existing stopped-Pi path does.
  - Log a `recovery` event naming the cleared limit.
- To mark a limit, the error must be newer than the last `reset-limit` for that model. Record when a reset happened if you need to. Keep this as small as possible, and refuse with a clear message when you can't tell.
- When M is still marked, behaviour is unchanged.
- Document it in one line in `models.md`.


## Scope and boundaries
- **Allowed:**
  - `launch.py`
  - `model_fallback.py`
  - `test_launch.py`
  - `test_model_fallback.py`
  - `skills/dispatch/models.md`
- **Off limits:** everything else.
- **Sibling work:** sk-xr6.87 (stuck-review Fable, PR 346, republishing) touches `start` and step-up selection in `launch.py`. Keep out of that code. sk-xr6.89 is building in `loop_record.py`.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal with `TMPDIR=/var/tmp`, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests:
  - With the limit cleared, the live build continues on M without re-marking it, for both a live build and a finished one.
  - With M still marked, behaviour is unchanged.
  - The existing fallback tests pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.90 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.90-limit-cleared. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
