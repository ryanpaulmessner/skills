# Brief: sk-xr6.67

## This build
- Ticket: sk-xr6.67
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.67-abandon-closed-pr on fix/sk-xr6.67-abandon-closed-pr
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.67-abandon-closed-pr
- Base: bc7d9a408676549efa7047d61cb4af31eeca9c5f
- Report: ~/dev/utils/skills/builds/sk-xr6.67/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py retire --abandon` cleans up a build whose pull request was closed without merging, once the owner has dropped it. Today it refuses with `need a MERGED pull request for <branch> into <base>`, so the coordinator removes the worktree by hand and the local branch stays (the shell guard refuses a forced delete). Reported by the docket coordinator on 2026-12-21 for docket-xg4.37.2 (pull request 479, closed as superseded).


## Read first
- `docket show sk-xr6.67` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `check_retire` (only design rounds and `a.unchanged` skip `merged_pull()`), `merged_pull`, `local_base_merges`, the worktree removal and branch deletion in retire, and `ticket()`'s `--abandon` path.
- `skills/dispatch/closeout.md` and `recovery.md` where they describe abandoning a build.


## Tickets
sk-xr6.67

## Skills
- Use `tdd` at the CLI seam: `test_closeout.py` with a real Git repo and a bare origin, and a fake `gh`.
- First test red: a build with commits pushed to origin, its pull request `CLOSED` and unmerged, docket at `end` and `end` logged; `retire --abandon` removes the worktree and the local branch and leaves the remote branch.


## Decisions already made
- With `--abandon` and a branch with commits, accept a `CLOSED` unmerged pull request for that branch, or none; refuse while one is `OPEN`.
- Before removing anything, every local commit must be on origin. If not, refuse, name the commits, remove nothing.
- Remove the worktree with retire's existing keep rules and delete the local branch with the deletion retire already uses (no force flag the guard blocks). Never delete the remote branch.
- Merged retire, design rounds and `--keep` are unchanged.


## Scope and boundaries
- **Allowed:** `check_retire` and the retire path in `closeout.py`, their tests, and the abandon lines in `closeout.md` / `recovery.md`.
- **Off limits:** docket, `launch.py`, the merge guard.
- **Sibling builds** in `closeout.py`: sk-6us (retire keep rules and a worktree sweep, in a fix round now; the same function, so expect to merge it), sk-xr6.66 (`gh` rate-limit messages), sk-xr6.62 and sk-xr6.54 (publishing).
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests: closed-unmerged with the tip on origin is removed (remote branch kept); a local-only commit refuses and removes nothing; an `OPEN` pull request refuses. Existing retire and abandon tests pass unchanged.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.67 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.67-abandon-closed-pr. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
