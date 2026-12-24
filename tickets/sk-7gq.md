---
id: sk-7gq
title: "Owner steps for another machine: one short typed command that exists there, never a paste or a local file"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 125 merged: tickets skill requires one short typed tracked command per action for a step on another machine; reps went from 5 of 5 pasting long lines to 0 of 5. Hook check is dotfiles dot-frv (pull request 92)."
---

## For you
A step you carry out on another machine asks you to type one short command that already exists in the repo on that machine. It never needs text copied from this machine and never points at a file that only exists here.

## Why now
2026-12-16, from the docket coordinator: you answered two docket steps for another machine "cannot do" because there is no clipboard between the machines. The skills coordinator did the same on sk-g3x on 2026-12-15 and 16: three run sheets whose commands were long pasted lines, and the first stalled part way.

## Touches
skills/tickets/SKILL.md, the owner step lines: when the step names a machine other than this one, each action is one short command a person can type (a script or task already tracked in that repo, at most a few words), and evidence or notes never reference a path on this machine. If no such command exists there yet, the work to add one comes first as a ticket. A check where one can catch it: for example the recorded-asks or docket-owner hook refusing a step with a machine and a run command longer than a set length (requested from the dotfiles coordinator if it lives in the hooks).

## Leaves alone
Steps for this machine.

## How to check
Planted case: a step for another machine with a 150 character run line is refused or rewritten; a step with a short tracked command passes. Before and after reps for the skill line.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
