---
id: sk-xr6.44
title: "go --self leaves a granted ticket unclaimed, so it reads as stalled"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 289 at 3571139: go --self and delegated start claim a ticket started on a slot grant; all five gates passed at the published head."
stage: "end"
---

## For you
When the coordinator starts its own change on a slot grant, the ticket shows as being worked. The Stop check no longer reports it as stalled while its gates run.

## Why now
2026-12-21, skills coordinator. sk-xr6.43 had a 'new' grant, so its pickup was 'granted'. 'launch.py go sk-xr6.43 --self' took the slot and logged the build stage, but its claim loop (launch.py, the 'go and self' block near line 2316) only claims pickups that read 'unclaimed'. The ticket stayed open. 'docket ready --go' said building, 'docket stalled' said 'Nothing is working on this', and the stalled-go Stop hook blocked the turn. The coordinator claimed it by hand with docket update.

## Touches
skills/dispatch/scripts/launch.py: 'go --self' claims each build ticket that is not already in progress, whatever its pickup ('granted' and 'waiting_for_slot' as well as 'unclaimed'). Check the delegated launch's claim loop near line 1842 for the same gap. A test in test_launch.py.

## Leaves alone
Docket's pickup and stalled rules. The slot ask itself.

## How to check
A CLI test with fake docket: 'go --self' on a ticket whose pickup is 'granted' runs 'docket update TICKET --status in_progress'. A ticket already in progress is not updated again.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: claimed by hand; launch.py start skipped the claim because the pickup read 'granted' (the gap sk-xr6.44 fixes).
