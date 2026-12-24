# Brief: sk-qpu

## This build
- Ticket: sk-qpu
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/qpu-prepare-waiting on docs/sk-qpu-prepare-waiting
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): qpu-prepare-waiting
- Base: c8feca1a7d808629949a6a9a408d85054d4c730b
- Report: ~/dev/utils/skills/builds/sk-qpu/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
For a Go ticket that is waiting for a slot, the coordinator prepares the build (fills, brief, worktree) right away, and when the slot comes it only runs `launch.py start`. The docs say so, and the prepared state is visible.


## This round
One wording fix. sk-sj4 (PR 249, in review) makes `launch.py start` refuse unless `docket capacity --json` has an unexpired `granted` entry for the ticket and job. A place in `next` isn't enough any more. Your docs say to start when capacity "grants the ticket in `next`". Change every such line in `go-queue.md`, `launch.md` and `SKILL.md` to:

> start on the `[docket] Slot granted: <ticket>` notice, or on a `granted` entry for the ticket in `docket capacity --json`

Keep the rest:
- start even when the ready notice names another ticket
- start even when the pickup still says `waiting_for_slot`

No code change, and don't rerun the drills. Rerun the three gates, record them with `closeout.py gate`, and send the report again. Note the wording change in it.

## Read first
- `docket show sk-qpu` in the main checkout.
- `skills/dispatch/launch.md` (Dispatch from ready, Slots), `go-queue.md` (Slots, Hold), `SKILL.md` (Go queue table).
- `skills/dispatch/scripts/launch.py`: `go` (prepare, then start; "limit reached" leaves it prepared) and `start` (requires the ticket in `docket capacity next`; since sk-rdz it accepts a granted waiting_for_slot ticket).
- `go-state.py` and its tests: what a prepared, waiting ticket looks like there.


## Tickets
sk-qpu

## Skills
- `tdd` at `go-state.py` JSON if you add a `prepared` field: a waiting_for_slot ticket with a brief and a worktree reports `prepared: true`.
- `writing-for-agents` for the doc lines.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c8feca1a7d808629949a6a9a408d85054d4c730b: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- No new flag: `launch.py go` already prepares and stops at "limit reached". Document that as the step for any waiting Go ticket, and `launch.py start <t>` as the step on the grant.
- Follow `docket capacity next`, not the ticket a `[docket] ready:` line names (they differ until docket-nwi.17).
- Don't add holds for prepared waiting tickets. (Lesson sk-m9z covers the stop hook that flags them; leave the hook alone.)


## Scope and boundaries
Allowed: `skills/dispatch/launch.md`, `go-queue.md`, `SKILL.md` (one line), `scripts/go-state.py` and its test.

Off limits:
- `launch.py` (sk-oc9 and sk-vpo are changing it), `closeout.py` (sk-ujc), the brief template (sk-oc9, sk-uxi), docket, dotfiles hooks.
- Running siblings: sk-oc9, sk-ujc, sk-uxi, sk-vpo. Expect small doc merges in `SKILL.md` and `launch.md`.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-qpu devserve up`; otherwise use the launch owner qpu-prepare-waiting. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-qpu/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Design
None: nothing a user sees changes.

## Done when
- The docs describe prepare-while-waiting and start-on-grant, and any go-state change has its test.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-qpu --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/qpu-prepare-waiting. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

