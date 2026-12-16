---
id: sk-pif
title: "closeout.py publish passes a design pull request in one run"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 109; 272 dispatch tests pass on the combined tree and check.py is clean."
---

## For you
Publishing a build that changes what a user sees takes one run instead of two full ones.

## Why now
2026-12-15, docket coordinator t1fx, on all seven design pull requests published today: check_publish requires the body's 'Captured: <base> <head>' line to name the current HEAD; then the merge of the base and the documents commit move HEAD; the push step re-checks against the new HEAD and refuses, after the gates already ran. The coordinator must edit the line and run everything again.

## Touches
- skills/dispatch/scripts/closeout.py publish: either do the base merge and documents commit before reading HEAD for the Captured check, or accept a captured SHA when nothing outside builds/ differs between it and HEAD ('git diff --quiet CAPTURED HEAD -- . :(exclude)builds'). Decide and say why; the second keeps the captures honest when the merge brings in other code only if that is also checked, so prefer the order change unless it breaks resume.
- test_closeout.py

## Leaves alone
A Captured line that names a commit whose product code differs from what is published still refuses.

## How to check
Tests on a scratch repo, failing first: a design body with Captured naming the build's last commit publishes in one run when the base has moved and documents are added; a Captured line naming an older commit with different code still refuses.

## Risk or cost
The Captured line is the proof the screenshots match the code; loosening it wrongly lets stale captures through.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: 2026-12-15 t1fx: first real design publish with the new rule (docket-4kb.8, docket pull request 227) passed in one run with 'Captured: <base tip> <build tip before publish>'.
