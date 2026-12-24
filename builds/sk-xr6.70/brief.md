# Brief: sk-xr6.70

## This build
- Ticket: sk-xr6.70
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.70-review-file on fix/sk-xr6.70-review-file
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.70-review-file
- Base: 6538341aac230397d1986f8af09e4bffe7465e00
- Report: ~/dev/utils/skills/builds/sk-xr6.70/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A build the coordinator has reviewed stops blocking the stop hook once the review is saved where the close-out steps say to save it, whatever else the build waits on. Today go-state drops a report from `unreported` only when `builds/<ticket>/review<N>.md` for the same round is newer than `report<N>.md` (sk-xr6.55). `docket doc path review <id> --next` numbers reviews by count, not round, and close-out doesn't say where to save a review, so the docket coordinator hand-wrote a `- Reviewed:` line into docket-e8q's loop.md on 2026-12-21.


## Read first
- `docket show sk-xr6.70` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/go-state.py`: `has_newer_review_file`, `unreported`, `REPORT_NAME`, and where reports are filtered (`publishing`, `reviewed`, fix-round waits).
- The sk-xr6.55 tests for `has_newer_review_file` in `test_go_state.py`.
- `skills/dispatch/closeout.md` step 2 and `go-queue.md`'s `unreported` line.


## Tickets
sk-xr6.70

## Skills
- Use `tdd` at the CLI seam: `test_go_state.py` with fake docket, hc and gh.
- First test red: a build with `report-r3.md` and a newer `review.md` (no `review-r3.md`) is still listed in `unreported`.


## Decisions already made
- A report is reviewed when any regular file named `review.md` or `review-r<N>.md` in the same `builds/<ticket>/` folder is newer than the report. Same safety checks as today (regular files, no symlinks, folder resolves to itself).
- An older review file leaves the report listed.
- `closeout.md` step 2: save the review with `docket doc path review <ticket> --next`, and one sentence that a saved review newer than the report takes it off `unreported`. Match `go-queue.md`'s line to it.
- No change to docket or to the stop hook.


## Scope and boundaries
- **Allowed:** `go-state.py`, `test_go_state.py`, `closeout.md` step 2, `go-queue.md`.
- **Off limits:** docket, `closeout.py`, `launch.py`, the hooks.
- **Sibling builds:** sk-xr6.35 (closeout.py retire) and open PR 311 (sk-xr6.58, go-state parked-repo holds). Keep your diff to the review-file check.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- go-state tests: the case above leaves `unreported`; an older `review.md` keeps it listed; the sk-xr6.55 same-round tests pass unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.70 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.70-review-file. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
