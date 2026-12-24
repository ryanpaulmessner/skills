# Brief: sk-0kq.9

## This build
- Ticket: sk-0kq.9
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/0kq9-retire-prepared on fix/sk-0kq.9-retire-prepared
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 0kq9-retire-prepared
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-0kq.9/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py retire` can close and clean up a ticket whose build was prepared (worktree, branch, brief, `loop.md`) but never started, instead of refusing with "missing Terminal in loop.md".


## Read first
- `docket show sk-0kq.9` in the main checkout. The case is sk-k6c, cleaned up by hand on 2026-12-19.
- `skills/dispatch/scripts/closeout.py`: `retire`, `check_retire` and the terminal-removal steps.
- `loop_record.py`: how a prepared-only stage log ends (start → select → prepare).
- `skills/dispatch/closeout.md` step 8.


## Tickets
sk-0kq.9

## Skills
`tdd`, with fake hc and docket:
- `retire --close` on a prepared-only build closes the ticket, removes the worktree and branch, skips the terminal steps, and logs prepare → end. If prepare → end isn't an edge, use the abandon route in `x-house.abandon`, as other ends from early stages do.
- `retire --keep …` on a prepared-only build removes the worktree and branch, and keeps the ticket with its ask.
- A started build with no Terminal line still refuses, as today.
- An unpublished local commit on the prepared branch still refuses, as today.


## Decisions already made
- "Prepared-only" means the stage log's last stage is prepare and no Terminal field exists. Anything else keeps today's checks.
- The stage-log model gets the new end move if it needs it. Run the verify-factory-stage-log check and mutants.


## Scope and boundaries
Allowed: `closeout.py` retire, its tests, the stage-log model if needed, and `closeout.md` step 8.

Off limits: `launch.py`, and docket.

Running siblings, expect merges in `closeout.py`:
- sk-1fi (retire for research review)
- sk-cez (paths)
- sk-zss.3 (check entries)
- sk-xr6.17 (end row, PR 252)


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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0kq.9 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/0kq9-retire-prepared. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
