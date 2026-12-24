# Brief: sk-xr6.68

## This build
- Ticket: sk-xr6.68
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.68-after-pick-round on fix/sk-xr6.68-after-pick-round
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.68-after-pick-round
- Base: 6538341aac230397d1986f8af09e4bffe7465e00
- Report: ~/dev/utils/skills/builds/sk-xr6.68/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After the owner picks a design for a build that is still running, `launch.py round` sends the finishing round on the `after_pick` slot docket grants for it. Today `round` refuses that slot (`slot granted to after_pick, not fix_round; run docket slot ask <t> fix_round`) and the coordinator falls back to `hc send` plus a hand-written recovery event. Reported twice on 2026-12-21 by the docket coordinator (docket-2tn, docket-xg4.35).


## Read first
- `docket show sk-xr6.68` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py`: `start()` where `job` is chosen (`resuming` always maps to `fix_round` or `step_up`), `after_pick()`, the `design` command, `prepare_round`, `check_round_pickup`, and how the stage log records an after-pick start (`design -> build`) today.
- `skills/dispatch/scripts/loop_record.py`: the Design line and the stage log.
- `factory/factory.yaml` and `docs/specs/factory-runner.md` for the after-pick and fix-round rows.


## Tickets
sk-xr6.68

## Skills
- Use `tdd` at the CLI seam: `test_launch.py` with a fake docket and Herdr.
- First test red: a live build whose stage log is at `design`, with the pick recorded by `launch.py design`, and docket granting `after_pick`: `launch.py round <t> --from <file>` sends the round and logs `design -> build`, with no `fix_round` ask.


## Decisions already made
- A round into a live terminal asks for `after_pick` when `after_pick(ticket, loop_text)` is true and the loop's Design line records an answered pick; otherwise `fix_round` (or `step_up`) as today.
- With an enforced grant (grant redemption, sk-xr6.34), the redeemed job must match that same choice.
- The stage log records `design -> build` the way a new-terminal after-pick start does; no recovery event.
- `launch.py design`, new-terminal after-pick starts and ordinary fix rounds are unchanged.
- If the stage-log model (`.claude/skills/verify-factory-stage-log`) needs a row for this path, add it and a mutant; say so in the report.


## Scope and boundaries
- **Allowed:** `launch.py`, `loop_record.py` if needed, their tests, the stage-log model files, and the round or after-pick lines in `skills/dispatch/launch.md` / `models.md`.
- **Off limits:** docket, `closeout.py`.
- **Sibling builds** in `launch.py`: sk-6us (worktree location), sk-xr6.63 (build name length), sk-xr6.64 (recovery states). Keep your diff to the round's job choice.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests: the after-pick round above; the same build with a `fix_round` grant is refused with a message naming `after_pick`; a live build at `build` with a `fix_round` grant is unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.68 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.68-after-pick-round. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
