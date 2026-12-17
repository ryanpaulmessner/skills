---
id: sk-d4k
title: "closeout.py retire --keep --waits-on refuses a ticket in another configured repo"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 87 at head fd2328f: retire --waits-on looks the ticket up in every configured repo. 213 tests."
---

2026-12-14: 'closeout.py retire sk-1el --keep ... --waits-on docket-nf6' refused at check_retire: it runs 'docket show docket-nf6 --json' in the skills checkout ('ticket not found'). 'docket hold --waits-on' accepts an open ticket in any configured repo, and go-state.py already resolves such dependencies across repos. Fix: resolve the target the same way go-state does (or let docket hold decide and drop the pre-check); test with a ticket in a second configured repo.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
