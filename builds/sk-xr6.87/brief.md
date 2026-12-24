# Brief: sk-xr6.87

## This build
- Ticket: sk-xr6.87
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.87-stuck-credit on fix/sk-xr6.87-stuck-credit
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.87-stuck-credit
- Base: 9f532f24e527a72b6d50d1e93d2c42bb62af9f98
- Report: ~/dev/utils/skills/builds/sk-xr6.87/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A stuck-review round never starts on a model marked limited in `limited.json`, and a `step_up` grant whose terminal is gone has one supported way forward. Docket's coordinator hit this on docket-1ph.4 (2026-12-23). Every Anthropic model was credit-marked, yet `launch.py round` asked for a `step_up` slot and started Pi on `anthropic/claude-fable-5-2`, which failed at once with `credit balance is too low`. After the terminal closed, every command refused or looped:
- `fallback`: inspect stopped build.
- `resume`: slot granted to step_up, not resume.
- `start`: already attempted.
- The grant expired, and docket granted `step_up` again.


## Read first
- `docket show sk-xr6.87` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/models.md`: Billing and fallback, especially the "Out of credit" and "Stuck review" bullets.
- `skills/dispatch/scripts/launch.py`, around the stuck and step-up selection. Search for `stuck = resuming and model is None`. Also read the `step_up` / `fix_round` job choice and `fallback` (`guard`, `finished_pi_limit`).
- `skills/dispatch/scripts/model_fallback.py`: `newest_fable`, `limits`, `choose`.
- `skills/dispatch/scripts/test_launch.py`:
  - `test_stuck_review_round_launches_newest_fable`
  - `test_sol_step_up_stays_on_sol_while_astra_is_limited`
  - `test_step_up_requires_step_up_grant`


## Tickets
sk-xr6.87

## Skills
- Use `tdd` at the `launch.py round` CLI seam with the existing fakes.
- First test red: with the newest Fable marked limited, a stuck round must not ask for a slot on Fable or start on it.


## Decisions already made
- When the stuck-review Fable is limited, the round does not step up. It stays on the recorded model, or on the first unlimited fallback entry if that model is also limited. It prints one line saying which model it chose and why, like the Sol/Astra message. It asks for the job that matches what it runs: `fix_round` when it stays, `step_up` only when it really moves.
- If every candidate is limited, the round refuses with the existing all-limited path (one `docket question new` command). It does not start.
- Recovery for an outstanding `step_up` grant whose round never got a working terminal: a stopped step-up whose Pi terminal is gone, with no report.
  - Pick the smallest documented route through existing commands.
  - Preferred: `launch.py round <ticket> --from <file>` accepts the existing grant when it re-decides the model, so the round reruns and the slot is not wasted.
  - It must not loop. Record a `recovery` event.
  - If you find the route needs a docket change, stop and report rather than editing docket.
- Document the recovery in one line in `models.md` under Stuck review.


## Scope and boundaries
- **Allowed:**
  - `launch.py`
  - `model_fallback.py` (only if a helper is needed)
  - `test_launch.py`
  - `skills/dispatch/models.md`
  - `skills/dispatch/recovery.md` (one line, only if the route belongs there)
- **Off limits:** everything else, the docket repo included.
- **Sibling work:** nine skills PRs await merge. None touches the stuck/step-up selection. PR 339 (sk-xr6.74) changes how `launch.py` redeems grants. Keep your diff out of the redemption code; if you can't, say so in the report.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests:
  - A stuck round with the newest Fable limited stays on an unlimited model and asks for `fix_round`.
  - With everything limited, it refuses.
  - The existing Fable step-up tests still pass.
  - One test covers the stale `step_up` grant route in the Decisions.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.87 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.87-stuck-credit. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
