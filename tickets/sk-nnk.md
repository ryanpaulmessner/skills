---
id: sk-nnk
title: "Launch a build or a fix round with one command and one file"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 130 merged: launch.py go prepares, fills and starts from one fills file; round --from takes a findings-only file and carries the other sections over. 357 tests pass. First real use is the next launch."
---

## For you
Launching a build is one command that takes the brief file, and a fix round takes a file with only the findings. Today a launch is prepare, fill and start (plus round), and every fix round refills eight headings.

## Why now
You answered docket-q-b7a29bbe65677737 on 2026-12-16 with all nine cuts from the bureaucracy check. Numbers below are from the docket coordinator's list of what is ours to build.

## Touches
- (1) `launch.py`: one command that prepares, fills from the given file and starts; the separate verbs stay for recovery.
- (5) `launch.py round`: takes a findings file; Goal, Read first, Scope, Browser checks and Design carry over from the previous brief unless the file replaces them.

## Leaves alone
What a brief must contain for a first launch; capacity, Go and design checks; the stop guard.

## How to check
One command launches a scratch ticket from a fills file. A round with a file holding only `## This round` and findings produces a complete brief-r2 and reaches the live build.

## Risk or cost
Small. `launch.py` is on every coordinator's path in every repo, so the old verbs must keep working.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
