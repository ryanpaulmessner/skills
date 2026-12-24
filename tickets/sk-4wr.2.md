---
id: sk-4wr.2
title: "Start and find a chat and coordinator pair per repo"
type: feature
status: closed
priority: 2
parent: sk-4wr
blocked_by: ["sk-4wr.1"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 120 merged: coordinator-start --pair starts or reuses the coordinator and the owner-chat session for a repo in one space; chat.md and the orient role block added; either role can run on pi. 318 tests pass. First live run is the owner trying the pair."
---

## For you
One command starts or finds the pair for a repo: `<repo>-chat` (role=owner-chat) and `<repo>` (role=coordinator) in one Herdr space. orient reports each role its own summary.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
coordinator-start, orient SKILL.md, dispatch brief template line 6 and closeout attribution (no Claude-only assumption; pi must be able to run either role).

## Leaves alone
The global coordinator role. Existing single-session coordinators in other repos.

## How to check
Start the pair in skills; start it again and get the same two sessions; kill one and recover it from records; a duplicate role is refused.

## Risk or cost
Medium. A wrong lookup could address the wrong session; match on machine, main checkout and role, never a name.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
