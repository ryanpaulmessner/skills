---
id: sk-d8o
title: "Let design-pack check state machines without an owner /statechart step"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 186: design-pack runs scripts/statechart directly, no owner /statechart step; 5/5 live sessions filed no step."
kind: break_fix
---

## For you
A design pack can check its proposed state machines without waiting on you to run `/statechart`. A spec stalls on you only for real decisions, not for a model check an agent can run.

## Why now
2026-12-18, via docket-chat (t2hd): `/statechart` is owner-invoked, but `design-pack` requires it for every proposed machine, so every project spec stalls on an owner step.

## Touches
- `skills/design-pack/SKILL.md`, the state machine part: find what `/statechart` provides (where it is defined and whether it is a skill, a command or a tool), and whether the model check it runs can run without the owner (a script, or the same check as an agent step).
- If it can: design-pack runs it and shows the result in the pack, and the owner reviews the pack.
- If it truly needs the owner: say so in the ticket, and file it as one `ask.py step` per spec, not per machine.

## Leaves alone
The state-machine-skeleton principle and the pack's other views.

## How to check
A design pack with two proposed machines completes its model check with no owner step. Or, if the owner is truly needed, exactly one step is filed for the spec.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
