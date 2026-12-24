---
id: sk-3ww
title: "Skills say when to file an inbox message instead of a question or a step"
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
close_reason: "PR 123 merged: tickets skill names the inbox command and a runnable decision example; retrieval reps went from 0 of 5 to 5 of 5 on all three cases."
---

## For you
Answers to your own questions and findings worth reading later arrive as inbox messages in docket, not as chat lines that scroll away. Decisions and things only you can do stay questions and steps.

## Why now
2026-12-16, from the docket coordinator: docket now has an inbox (the message new command, with a sender name, an optional ticket, the text you asked, a title and a body). No skill mentions it, so coordinators and builds do not use it. It is also the "Inbox keeps the answers" half of the split design (builds/sk-rep/plan.md section 6).

## Touches
One or two lines in skills/tickets/SKILL.md (the record kinds) and one in skills/dispatch (coordinator and chat.md): file a message for an answer to a question the owner asked and for a finding he should read later; never for a decision or a required action; never copy an existing message. Build sessions send findings to the coordinator, which files the message. Tested per writing-for-agents with a baseline.

## Leaves alone
Docket itself. The one ask, one record rule.

## How to check
Before and after reps: given an owner question answered by a build report, the session files one message and no question; given a decision, it files a question and no message.

## Risk or cost
Small. Skill text budgets are tight (dispatch SKILL.md cap, always-on tokens): replace, do not append.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
