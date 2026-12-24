---
id: sk-rdz
title: "launch start: accept a granted ticket that ready --go still shows waiting_for_slot"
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
close_reason: "Merged in PR 226: launch start accepts a granted ticket that ready --go still shows waiting_for_slot; a waiting ticket without a grant is still refused. 718 tests OK on both Pythons."
---

## For you
Builds start on the slot docket grants them, instead of the slot sitting stuck.

## Why now
Docket's coordinator, urgent: docket PR 408 (docket-nwi.11) made docket capacity grant slots on read, while docket ready --go still ranks per read (until docket-nwi.17). A granted ticket can show pickup waiting_for_slot, and launch.py start refused it with 'not unclaimed in docket ready --go'. Grants don't lapse until docket-nwi.12, so the slot stayed stuck. Hit live on sk-ujc.

## Touches
skills/dispatch/scripts/launch.py start: accept pickup waiting_for_slot when the ticket is in capacity next. test_launch.py: a granted ticket starts; a waiting ticket without a grant is still refused.

## Leaves alone
docket's ranking and grants.

## How to check
The two tests pass; the dispatch suites pass on both Pythons. Live: sk-ujc started on its grant with the patched launch.py.

## Risk or cost
Low; affects every project's launches on this machine.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
