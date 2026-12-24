---
id: sk-lu6
title: "Owner steps and questions name a terminal address instead of the space and tab"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-4wr.8"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 139 merged: the tickets skill says to name the Herdr space and tab in owner asks, never the terminal address. Reps 0/5 to 5/5. Filed by the owner chat session during the trial day."
---

## For you
Steps and questions tell you where to go by the Herdr space and tab you can see, such as "the skills-chat tab (tab 2) in the skills space", never by a terminal address like t2b8.

## Why now
Step sk-s-cfdf0ee09afa5617 (trial day, sk-4wr.8) said "talk to the chat pane (t2b8)". The owner could not find it, because addresses are never shown to him. He confirmed this lesson in sk-q-d625c20678d7a086 on 2026-12-16. skills/tickets/SKILL.md:58 already bans ticket shorthand in owner records but says nothing about terminal addresses.

## Touches
One clause in skills/tickets/SKILL.md:58 (owner-record wording) and, if it lets addresses through, the step wording in skills/dispatch/SKILL.md:54. Tested per writing-for-agents with a baseline.

## How to check
Before and after reps of a coordinator prompt that must send the owner to a live session: after the change, none of them puts an hc address in the step or question text, and each names the space and tab.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
