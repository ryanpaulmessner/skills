---
id: sk-d8n
title: "Chat reported an approved PR as unapproved when docket pull show was unavailable -> chat.md rule plus go-state read"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in PR 153: chat.md reports a failed or unavailable read as unknown, with a test"
---

## For you
On 2026-12-17 ~15:09 UTC owner-chat t2fx told the owner PR 151 had no approval. It was approved; docket pull show returned 'unavailable' because GitHub's GraphQL rate limit was exhausted, and chat read that as not approved.

## How to check
check: repo test, skills/dispatch/scripts (the read chat uses for pull state)
blocks: a pull read that fails or returns unavailable being reported as 'no approval'
passes: an available read with approved=false reported as awaiting Approve
Build state: filed.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
