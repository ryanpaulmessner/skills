---
id: sk-y87
title: "A stop's owner hold shows the owner a step card with nothing to do -> hold the stopped ticket without an owner step"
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
close_reason: "Merged in PR 156: stop holds with a re-scope hold naming resume-in-chat, no owner card; resume done releases it; go-state accounts for it. instruction:<id> target follows in sk-o52."
---

## For you
On 2026-12-17 15:46Z instruct.py stop placed docket hold sk-3k1 --waits-on owner --reason "Stopped on the owner's instruction fb8ea348429a". Docket shows an owner hold as a step card; the owner saw a card with no action and marked it done (15:49Z, 'doesn't really have any action'). The owner's next action for a stop is 'resume <ticket>' in chat, not a card.

## How to check
check: repo test, skills/dispatch/scripts/test_instruct.py
blocks: instruct.py stop running docket hold <ticket> --waits-on owner
passes: the stop still holds the ticket (a waits-on that is not an owner step, e.g. the instruction's own record or a rescope hold whose reason says to say 'resume <ticket>' in chat), and resume releases it
Build state: filed.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
