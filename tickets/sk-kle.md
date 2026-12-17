---
id: sk-kle
title: "One-run design publish sends a Captured line docket's window accepts"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 111; 278 dispatch tests passed on the branch under current Python and 3.9; the real docket pull check-body reply shape was probed and matches."
---

## For you
A design pull request published in one run is no longer sent back by your Pull requests screen as 'stale or duplicate Captured'.

## Why now
2026-12-15, docket coordinator t1fx: docket pull requests 227 and 229, the first published with sk-pif (pull request 109), were sent back. Docket's checklist requires the Captured head to equal the pull request's actual head. sk-pif lets the body name the build tip before publish, but the pushed head is the report commit after it (86acdc0 named, 929e800 pushed). t1fx corrected both bodies by hand with gh pr edit. Regression from sk-pif: its tests used a fake gh and never ran docket's own check.

## Touches
- skills/dispatch/scripts/closeout.py publish, design builds: after the comparison that proves nothing outside builds/ differs between the captured tip and the final head, the body sent to GitHub carries 'Captured: <base> <final head>'. The pr.md in the main checkout keeps what the coordinator wrote; the posted body need not equal it (it is already not committed for design builds).
- when the installed docket has 'docket pull check-body' (docket-hp7.2, docket pull request 223), run it on the posted body at the end of publish and fail loudly if it refuses; older docket: skip, as today
- test_closeout.py: the posted body's Captured head equals the pushed head; a retry posts the same line

## Leaves alone
Docket's rule (the Captured head equals the pull request head) stays strict: one definition, in docket. The refusal when product code differs.

## How to check
Tests, failing first: one-run design publish posts a body whose Captured head is the pushed head; with a fake 'docket pull check-body' that refuses, publish reports the refusal. Then the real one: t1fx publishes a design build and the window accepts it without a hand edit.

## Risk or cost
The posted line names a commit the screenshots were not literally taken at; it is only written after the script proved the product code is identical.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: 2026-12-15 t1fx: all four docket-hp7 queries are installed (docket integration tip fc0a461; contracts under ~/dev/utils/docket docs/). (1) 'docket stalled --json': existing keys tickets, skipped unchanged; new keys board, stale_holds, finished_epics, go_outside_queue, needs_design, needs_attention, skipped_builds, unreported, unreported_reason; contract docs/specs/docket.md decision 39; key mapping in docket builds/docket-hp7.1/report.md. (2) 'docket pull verify-design "TICKET QUESTION PROPOSAL OPTION" --json' and 'docket pull check-body FILE BASE HEAD TICKET... --json': exit 0 with {version:1,complete:true,gaps:[]} when complete, exit 1 with gaps [{subject,item,reason}] otherwise; usage or file errors exit nonzero, possibly without JSON; contract docs/specs/design-verification.md; mapping in builds/docket-hp7.2/report.md; verified on the real pull 227 body (complete with the pull request's actual head). (3) 'docket doc show loop TICKET --json'; contract docs/loop-json.md; 127 of 127 real loops return JSON. (4) 'docket pull checkout URL --json' -> {checkout, reason}; 'docket guard paths --json'; contract docs/guard-facts.md; pull show keeps exactly five keys.
- 2026-12-15 user: 2026-12-15 t1fx: first real design publishes after the fix (docket pulls 233, 234): posted Captured head correct, 'docket pull check-body' passed, no hand edit. Both took two runs for a real reason: the integration tip had moved, so publish's merge changed code outside builds/ and it refused at documents, before the gates, with the new Captured line.
