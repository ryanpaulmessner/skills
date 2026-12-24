# Brief: sk-xr6.71

## This build
- Ticket: sk-xr6.71
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.71-closed-design-round on fix/sk-xr6.71-closed-design-round
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.71-closed-design-round
- Base: 6538341aac230397d1986f8af09e4bffe7465e00
- Report: ~/dev/utils/skills/builds/sk-xr6.71/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py retire <ticket> --design-round --discard-design-branch` retires a design round whose ticket was closed while it ran, leaving the ticket closed. Today it fails partway: on 2026-12-21 the docket coordinator's docket-xg4.41 (closed as "already fixed on main") stopped with `failed at ticket docket-xg4.41: unexpected status for docket-xg4.41: closed` after `check_retire` and `sync_main` had run, leaving its worktree and branch.


## Read first
- `docket show sk-xr6.71` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `check_retire` (line ~1554, including the `a.mockups` branch that skips image and question checks under `--discard-design-branch`), `check_round_history`, `ticket()` (line ~1793: the `if a.mockups:` status check and reopen), `remove_branch` and `archive_design_branch`, and how `execute` reports the ticket step.
- Existing design-round retire tests in `test_closeout.py`: `test_self_round_discard`, `test_retire_keeps_a_dirty_answered_design_round`, `test_design_round_retire_leaves_the_stage_at_design`.
- `skills/dispatch/closeout.md` step 3.


## Tickets
sk-xr6.71

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py` with real Git and fake docket and hc.
- First test red: a design round whose ticket is `closed` retires with `--design-round --discard-design-branch`; today it exits 1 at the ticket step.


## Decisions already made
- With `--design-round --discard-design-branch`, a `closed` ticket is accepted and left untouched (no status change, no notes); the rest of retire runs as for an open one, and the stage log records `retired design round` as today.
- The ticket status check for design rounds moves into `check_retire`, before any step changes anything. `ticket()` keeps only the reopen of an `in_progress` ticket.
- Without `--discard-design-branch`, a `closed` ticket refuses at `check_retire` with a message naming `--discard-design-branch`.
- No change to docket or to the factory graph. If the stage-log model needs a change, stop and report instead.


## Scope and boundaries
- **Allowed:** `closeout.py` (retire's design-round paths only), `test_closeout.py`, `closeout.md` step 3.
- **Off limits:** docket, `launch.py`, `go-state.py`.
- **Sibling work** in retire: open PRs 263 (sk-1fi `--review`), 314 (sk-xr6.67 abandon of a closed PR), 319 (sk-6us live-terminal refusal) and 323 (sk-xr6.35 `--spec-epic`). Keep your diff to the design-round status check.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests: the closed-ticket discard above (worktree gone, branch archived, ticket still closed, stage log on the graph); the same without `--discard-design-branch` refuses at `check_retire` with nothing removed; existing design-round retire tests pass unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.71 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.71-closed-design-round. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
