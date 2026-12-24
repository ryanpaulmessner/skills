# Brief: sk-xr6.19

## This build
- Ticket: sk-xr6.19
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr6-19-stage-retry on fix/sk-xr6.19-stage-retry
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-19-stage-retry
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-xr6.19/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A launch's stage move is logged even when `docket stage` refuses once and accepts a moment later. When it really fails, docket's full error is shown before the by-hand commands, so the cause can be found.


## Read first
- `docket show sk-xr6.19` in the main checkout: the docket-xg4.26 case from 2026-12-19.
- `skills/dispatch/scripts/loop_record.py`: `_docket`, `_append_entry` (the half-written logic around lines 360 to 390), and `record_stage`.
- `launch.py`: `_log_failed`, and how `factory_step` catches the error.
- `docket stage --help`.


## Tickets
sk-xr6.19

## Skills
`tdd`, with a fake docket:
- `docket stage` fails once, then succeeds: the move is logged once, with no by-hand output.
- It always fails: launch prints docket's full stderr, then the by-hand commands, as today.
- It fails after actually setting the stage (a read-back shows the new stage): no second call. The entry is appended through the existing half-written path.
- The verify-factory-stage-log check and mutants still pass.


## Decisions already made
- On a nonzero exit, read docket's stage back. If it's unchanged, wait about 2 seconds and retry once. If it has changed, treat the change as done.
- Keep docket's full stderr in the raised error. Never swallow it.


## Scope and boundaries
Allowed: `loop_record.py` (`_docket`, the stage call), `launch.py` (`_log_failed` message), their tests, and the stage-log model if it models the retry.

Off limits: docket.

Running siblings, expect merges in `loop_record.py` and `launch.py`:
- sk-cez (paths), sk-e7g (start model), sk-1fi, sk-0kq.9
- sk-zss.3 (check entries)
- PRs in review: 243 (event fields), 252 (end row)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.19 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-19-stage-retry. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
