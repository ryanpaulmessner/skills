---
id: sk-aic
title: "ask.py silently reuses a ticket's open question for a different ask"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #161 merged at 256a44c; ask.py refuses a different open question or step (exit 2, names the open record and the withdraw-then-combine path); reuse unchanged for the same ask and open pull requests."
---

## For you
When a ticket already has an open question, ask.py prints "reused" for a new, unrelated question and files nothing. A coordinator relaying a build question or a fresh owner report must withdraw the old question and refile a combined one, or the new ask is never recorded.

## Why now
Happened twice on 2026-12-17 (sk-aie three-part build question; sk-stz model switch plus owner-chat scope). The stop hook then flagged the unrecorded ask.

## Touches
skills/dispatch/scripts/ask.py (reuse rule and its message), its tests, tickets skill Owner asks wording.

## Leaves alone
Merge and PR asks (still refused). Reuse of a truly duplicate ask.

## How to check
With an open question on a ticket, asking a different question either files it or refuses with a message naming the open question and the combine/withdraw path; tests cover both.

## Risk or cost
Small. Loosening reuse could let duplicate asks through; keep exact-duplicate reuse.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
