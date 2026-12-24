# Brief: sk-sj4

## This build
- Ticket: sk-sj4
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/sj4-grant-only on fix/sk-sj4-grant-only
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sj4-grant-only
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-sj4/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`launch.py` starts a build only on a live docket grant that matches the ticket and job. The coordinator no longer admits work from free capacity (`remaining > 0`).


## This round
Your PR conflicts with main. Today's merges (PRs 241–245, 248, 251, 252, 254, 258, 259, 262, 264, 265 and 267) changed the same code. Merge `origin/main` into your branch with `git merge origin/main` in the worktree. The coordinator has already fetched it, so don't fetch.

Resolve every conflict so that both sides' behaviour survives. Each side's intent is in its merged PR on GitHub (`gh pr view <n> --repo rpmessner/skills`) and in `builds/<ticket>/report.md` in the main checkout. Where the two sides genuinely contradict, keep main's behaviour, adapt yours on top of it, and say so in the report. Don't drop a test from either side.

Then:
- Commit the merge as its own commit.
- Rerun every gate in your brief's **Done when**, in order, and record them with `closeout.py gate`.
- Write the round report to the path below. List each conflicted file and how you resolved it.

Running siblings are resolving the same kind of conflict: sk-sj4, sk-0kq.8, sk-rjs, sk-cez, sk-uxy, sk-e7g and sk-tyn. Don't wait for them.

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
