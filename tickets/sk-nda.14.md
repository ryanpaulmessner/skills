---
id: sk-nda.14
title: "closeout.py approved <ticket>: checks the owner's recorded accept for the build's pull request and prints the one merge command"
type: task
status: closed
priority: 2
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 53. Live: approved refused before the accept (exit 2, naming the URL), printed \"approved <url>\" and the merge command after it, and \"already merged\" afterwards; that printed command did the merge."
---

## Incident
2026-12-13/14: before each of about fifteen merges the coordinator ran 'docket question show <id> --json', compared answer and pull URL by eye, then typed the merge. retire checks the accept only after the merge. The guard requires the merge to be a single plain command typed directly (it refuses it inside a chain or a script string), so the command itself cannot merge.

## Build
'closeout.py approved <ticket>': finds the branch's open pull request, requires an answered accept whose pull URL equals it (same check retire uses; --approved-in-chat for repos outside docket's config), exits 0 and prints exactly the merge command to run next; otherwise exits 2 naming what is missing. closeout.md step 6 names it.

## Acceptance
- [ ] Tests: accept present; none; declined; wrong URL; pull request already merged
- [ ] Used for one real merge
