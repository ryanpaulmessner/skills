---
id: sk-k1q
title: "Dispatch scripts use docket's own queries for hold staleness, finished epics, loop records and pull request bodies"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Both rounds merged (pull requests 110 and 112). With the installed docket the scripts take the board, build records, design approval and checkout paths from docket; 285 dispatch tests pass on the combined tree. Verified live after merge: go-state under python -I and this retire both ran through docket."
---

## For you
The coordinator's board check and docket's screens stop disagreeing about which holds are stale and which epics are finished.

## Why now
2026-12-15, review by docket coordinator t1fx: record logic in the dispatch scripts duplicates docket-core and has drifted: hold staleness (core applies the grace period only to rescope holds, go-state.py to every non-waiting hold), finished epics (core counts open descendants, Python direct children), three loop.md parsers with two different regexes, the design-line check, and a hand-written parser for pull request bodies. t1fx is filing docket tickets to offer each as one docket query; add their ids here when relayed.

## Touches
- skills/dispatch/scripts/go-state.py, launch.py, closeout.py: replace each duplicated rule with the docket query once it is installed; until then, one loop.md parser shared by the three scripts

## Leaves alone
Glue that only skills can do (Herdr terminals, worktrees, gh).

## How to check
Per rule replaced: the existing tests pass against a fake docket printing the new query; one test per drifted case (a non-rescope hold inside the grace period; an epic with an open grandchild) shows the script now agrees with docket.

## Risk or cost
Depends on docket shipping the queries; an old docket must keep working (fall back as sk-h7n does for 'docket branch').

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: 2026-12-15 t1fx: docket side is epic docket-hp7 (Backlog, owner's Go): docket-hp7.1 one board call (stale holds, finished epics, hidden approvals); docket-hp7.2 verify a Design line and a pull request body; docket-hp7.3 loop record as JSON; docket-hp7.4 checkout path from pull show and guard paths. Each script rule here is replaced when its query is installed.
- 2026-12-15 user: 2026-12-15 round 1 (build t24x): go-state matches docket-core on stale holds and finished epics; one loop.md parser (loop_record.fields). Remaining, per docket child: hp7.1 board query replaces stale holds, finished epics, hidden approvals, and closeout.py retire's 'epic finished' notice (still direct children only); hp7.2 Design line and pull request body verification; hp7.3 loop JSON in all three readers; hp7.4 checkout path from pull show and guard paths. Keep the older-docket fallback for each.
- 2026-12-15 user: 2026-12-15 t1fx: all four docket-hp7 queries are installed (docket integration tip fc0a461; contracts under ~/dev/utils/docket docs/). (1) 'docket stalled --json': existing keys tickets, skipped unchanged; new keys board, stale_holds, finished_epics, go_outside_queue, needs_design, needs_attention, skipped_builds, unreported, unreported_reason; contract docs/specs/docket.md decision 39; key mapping in docket builds/docket-hp7.1/report.md. (2) 'docket pull verify-design "TICKET QUESTION PROPOSAL OPTION" --json' and 'docket pull check-body FILE BASE HEAD TICKET... --json': exit 0 with {version:1,complete:true,gaps:[]} when complete, exit 1 with gaps [{subject,item,reason}] otherwise; usage or file errors exit nonzero, possibly without JSON; contract docs/specs/design-verification.md; mapping in builds/docket-hp7.2/report.md; verified on the real pull 227 body (complete with the pull request's actual head). (3) 'docket doc show loop TICKET --json'; contract docs/loop-json.md; 127 of 127 real loops return JSON. (4) 'docket pull checkout URL --json' -> {checkout, reason}; 'docket guard paths --json'; contract docs/guard-facts.md; pull show keeps exactly five keys.
- 2026-12-15 user: 2026-12-15: hold on docket-hp7 released: all four queries are installed; starting round 2.
