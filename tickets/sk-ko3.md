---
id: sk-ko3
title: "Go queue treats wayfinder map tickets as the map session's, not builds"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-0kq"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 194: go-state gives Go'd wayfinder:* tickets a map pickup (label fallback until docket-pvj), never work or stalled; go-queue says hold them on the map epic, never --waits-on owner."
kind: break_fix
---

## For you
Wayfinder map tickets with Go (`wayfinder:research`, `prototype`, `grilling` and `task`) no longer show in the coordinator's Go queue as buildable or stalled. The map session works them, and the coordinator stops having to hold each one by hand.

## Why now
2026-12-18: docket-chat (t2hd) opened map sk-0kq. Ryan's Go on its children sk-0kq.1 to .3 put them in the coordinator's queue as `unclaimed` or `waiting_for_slot`, which triggered `[docket] ready` and `[dispatch] recheck` wakes. The stall hook would flag them too. They aren't builds: research is resolved by the map session's subagents, and grilling is live with Ryan. Wayfinder's own "claim first" step fails from owner-chat, because `docket update --status in_progress` is coordinator-only. So nothing marks them as being worked. The coordinator held all three by hand with `--waits-on owner`, which misstates what they're waiting on.

## Touches
- `skills/dispatch/scripts/go-state.py`: classify a Go ticket with a `wayfinder:*` label as `map` (worked by its map session). Not `unclaimed`, not counted against slots, not a launch candidate.
- `~/.claude/hooks/stalled-go.py`, through go-state: never flags them as stalled.
- `skills/dispatch/go-queue.md`: one row saying the map session works them.
- Tests.

The docket side is the docket coordinator's call: either `docket ready --go` pickup skips `wayfinder:*`, or owner-chat may claim wayfinder tickets. Raised with t2j6.

## Leaves alone
The wayfinder skill's flow, and the map epic itself.

## How to check
A go-state fixture with a Go'd `wayfinder:research` ticket lists it under `map`, not `unclaimed`. A plain ticket beside it stays `unclaimed`. The stall hook output names neither the map ticket nor its parent.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: Docket side chosen (t2j6, 2026-12-18): docket-pvj adds a 'map' pickup to 'docket ready --go' for wayfinder:* labels, and status changes stay coordinator-only. So sk-ko3 must accept 'map' as a pickup value in go-state.py's PICKUPS, and treat it as worked by the map session: not unclaimed, no slot, not stalled. Keep the label-based fallback so it works before docket-pvj ships.
- 2026-12-18 user: Seen 2026-12-18: holding a Go'd wayfinder ticket with '--waits-on owner' files an owner step whose instruction is the hold reason. Ryan got three meaningless Your steps (sk-0kq.3, .5, .6), marked them done, and that released the holds. Interim workaround: hold on the map epic ('--waits-on <map id>'), which files no step. go-queue.md should say so until sk-ko3 and docket-pvj land.
