---
id: sk-vk9
title: "Dispatch reads docket's new 'granted' pickup (docket-nwi.13)"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 239: dispatch reads docket's granted pickup, asks for build, design and step-up slots and releases its own slot at retire. Haiku build; coordinator reviewed the slot paths. Not yet checked against a live docket with slot verbs."
stage: "end"
---

## For you
Builds keep starting and fix rounds keep running when docket's ready --go starts reporting slot grants (docket-nwi.13). Docket's coordinator is holding that merge until this is in.

## Why now
docket-nwi.13 derives pickup from the slot history. A live grant reads pickup 'granted'. Asked finishing jobs (fix round, resume) read 'granted' or 'waiting_for_slot' instead of 'turn_ended'. Today:
- go-state.py PICKUPS (line 45) lacks 'granted', so go-state raises 'unknown pickup' and every wake reads as unknown.
- launch.py check_round_pickup (line 1277) allows only unclaimed, building and turn_ended. A fix round or resume on a granted or waiting job is refused.
- launch.py start (sk-rdz condition) allows unclaimed, or waiting_for_slot when in capacity next. A new job that reads 'granted' is refused.

## Touches
- go-state.py: add 'granted' to PICKUPS. Treat it like waiting_for_slot with a grant: the next action is launch.py start (new job) or the round/resume (asked job).
- launch.py start: accept pickup 'granted' when the ticket is in capacity next.
- launch.py check_round_pickup: also accept 'granted', and 'waiting_for_slot' when the ticket is in capacity next, for the asked job, with a live build.
- go-queue.md and SKILL.md's pickup list: add 'granted'.
- Tests for each, using docket JSON shaped as nwi.13 prints it (ask docket's coordinator for a sample if unsure).

## Leaves alone
docket, the old pickup values (still accepted until nwi.13 ships).

## How to check
go-state.py reads a ready --go fixture with 'granted' without raising. launch.py start starts a granted new job. launch.py round runs on a granted or in-next waiting asked job and still refuses a waiting job that isn't in next. The dispatch suites pass on both Pythons.

## Risk or cost
Low, additive. Merge before docket-nwi.13.

## Visual change
No

## Notes
Requested by docket's coordinator 2026-12-19.
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: docket-nwi.13 shapes (from docket's coordinator; made-up ids). ready --go --json adds no keys; only pickup values change:
- new start, granted: {"id":"apple-rjs","labels":[],"pickup":"granted","pulls_checked":false}
- asked fix round (turn-ended terminal), granted: {"id":"apple-gcu","pickup":"granted","pulls_checked":false}
- queued behind it: {"id":"apple-1nj","pickup":"waiting_for_slot","pulls_checked":false}
- design round granted (labels ["design"], design missing): pickup granted (was needs_design); while the pick is pending it stays needs_design with no why.
- a running --self build reads building; history pickups carry no why.
- ready --go --unclaimed keeps granted rows too.
- capacity --json granted[] {ticket, project, job, slot, at, expires}; waiting[] {ticket, project, job, place, ahead}.
- New verbs: docket slot ask <id> fix_round|resume|step_up|after_pick; docket slot self <id>; docket slot release <id>; --json {ticket, job, state: granted|waiting|running|freed, granted, waiting}; refusals exit 2.
- stalled: accounted {kind: waiting_for_slot, why: in_line, place: N} for history waits.
Scope for sk-vk9 stays the reads (go-state, start, check_round_pickup, docs). Calling docket slot ask from round/resume and step-up is a follow-up ticket, unless it's needed for a round to run at all after nwi.13; if so, report it rather than widening this build.
- 2026-12-19 user: Correction from docket: apple-rjs was the design round (labels ["design"]). A plain new start with a live grant: {"id":"apple-xyz","labels":[],"pickup":"granted","pulls_checked":false}.
- 2026-12-19 user: Scope widened per docket's coordinator (docket build-slots.md decisions 19, 20): round, resume, step-up and after_pick call 'docket slot ask <id> <kind>' and run only on the grant; --self uses slot self/release. Model moved to Opus for the wider change.
- 2026-12-19 user: Coordinator decisions on the build's questions: after_pick asked in prepare/go when the stage log shows a design stage; --self release on go failure and in closeout.py retire (scope widened to that call), plus a launch.md line.
