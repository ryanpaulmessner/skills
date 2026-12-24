---
id: sk-va5
title: "Tickets go under an epic by default"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #255"
stage: "end"
---

## For you
Agents file new tickets under an epic by default: a fitting open epic if there is one, otherwise a new epic for the group. Standalone tickets are only for one-off fixes, or work that doesn't split into several tickets and fits no existing epic.

## Why now
Owner, 2026-12-19: "i feel like epics should be the default and standalone for one-off fixes or something that doesn't cleanly split into multiple tickets or into another existing epic". Many tickets filed that day had no parent and scattered across Board and Graph.

## Touches
The tickets skill's filing section (look for a fitting epic and pass --parent; a request that will produce several tickets starts with its epic), dispatch's coordinator guidance for filing build reports' follow-ups, and to-tickets (already epic-first; check it says so plainly).

## Leaves alone
docket's CLI rules (no new refusal); existing tickets.

## How to check
The tickets skill states the rule and the standalone exceptions in two or three lines; a coordinator asked to file three related fixes files an epic with three children; a one-off fix stays standalone.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
