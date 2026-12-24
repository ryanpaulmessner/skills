# Brief: sk-sj4

## This build
- Ticket: sk-sj4
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/sj4-grant-only on fix/sk-sj4-grant-only
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sj4-grant-only
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-sj4/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`launch.py` starts a build only on a live docket grant that matches the ticket and job. The coordinator no longer admits work from free capacity (`remaining > 0`).


## Read first
- `docket show sk-sj4` in the main checkout, including its notes on the start race.
- `docket capacity --help`, `docket slot --help` and `docket ready --help` for the installed shapes. Check `docket capacity --json` lists `granted`.
- `skills/dispatch/scripts/launch.py`. sk-vk9 (PR 239, merged) already did part of this:
  - `slot_ask` for finishing jobs, with `fix_round`, `resume`, `step_up` and `after_pick`
  - `slots_supported`, `slot_self` and `release_slot`
  - `check_round_pickup`

  What's left: the `remaining > 0` admission paths, around lines 1485 and 1513 on main, and any start path that doesn't require a grant.
- `skills/dispatch/launch.md`, `go-queue.md` (Slots).


## Tickets
sk-sj4

## Skills
`tdd`, with a fake `docket capacity` and `docket slot`. Every start checks for a live grant matching the ticket and job, and refuses otherwise with the reason:
- a new build
- a design round
- a fix round, including one sent into a live terminal
- resume, restart and step-up
- the real build after a pick
- `--self`

Cases:
- A granted start succeeds.
- Not granted, lapsed, or granted to another job each refuse, naming which.
- A round into a live terminal without a grant is refused.
- Docket without the slot verb keeps today's behaviour (sk-vk9's `slots_supported` guard).


## Decisions already made
- The live-terminal exception and the `remaining > 0` admission go.
- Finishing jobs keep sk-vk9's ask-then-send flow; a start that isn't a finishing job needs `granted` in capacity for that ticket and job.
- Refusal messages say what to do: wait for the `[docket] Slot granted` notice and rerun the same command.


## Scope and boundaries
Allowed: `launch.py` (start, admission and pickup checks), its tests, `launch.md`, `go-queue.md` (Slots).

Off limits:
- docket's ranking and grant rules, and docket code
- `closeout.py`

Running siblings, expect merges in `launch.py`:
- sk-0kq.8 (resume and fallback)
- sk-xr6.16 (`worker` subcommand)
- sk-zss.3 (review checks at round)
- sk-xr6.13 (review-start, `round --sent-back`; publishing)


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
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-sj4 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sj4-grant-only. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
