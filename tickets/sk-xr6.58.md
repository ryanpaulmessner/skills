---
id: sk-xr6.58
title: "A hold that waits on a parked repo goes stale every hour with nothing the coordinator may do"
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
close_reason: "Merged in PR 311: parked-repo holds"
stage: "end"
---

## For you
When approved work in one repo waits for another repo that you have parked, the coordinator's hold stops being reported as stale while that repo stays parked. Today the stop hook flags the hold after an hour and offers three ways out (do it, check it, or file an owner step), but coordinators are forbidden to ask for a parked repo's return, so the only move is to re-record the same hold every hour.

## How to check
- sk-zss.5 on 2026-12-21: held because form-engine is parked; flagged stale at 61 minutes; `docket coordinator --json` still listed form-engine as parked.
- Wanted: a hold can name the parked repo it waits on (a new `--waits-on` target or a recheck command), and `go-state.py` `stale_holds` skips it while `docket coordinator --json` reports that repo parked, then lists it as ready to resume when the repo returns. If the hold target belongs in docket, report that instead of working around it here.
- CLI test in `test_go_state.py` for both states.

## Visual change
No
