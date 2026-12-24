---
id: sk-xr6.27
title: "Relaunch records: where an abandoned attempt's brief and loop go"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 300 at 100e57e: says where an abandoned attempt records go; gates passed at the published head."
stage: "end"
---

## For you
Relaunching a build never leaves files that make publish fail later.

## Why now
2026-12-20, docket coordinator: a relaunch left builds/docket-xg4.13/abandoned-2026-12-17/{brief,loop}.md untracked. closeout publish then refused at documents with 'not a document layout path'. No dispatch script writes that folder. A coordinator parked the old records there by hand, because recovery.md doesn't say where an abandoned attempt's records go.

## Touches
skills/dispatch/recovery.md: where to put an abandoned attempt's brief and loop. Either a named layout path that closeout's documents step accepts (for example builds/<t>/attempts/<n>-*.md, recorded in loop.md), or move them outside builds/. closeout.py's documents step: if an unknown path is under builds/<ticket>/, the error names that file and the recovery.md rule. Other repos' builds/ folders: a read-only scan for leftovers like this.

## Leaves alone
Docket's document layout rules, unless the chosen path needs one; if it does, route that to docket.

## How to check
A CLI test: an abandoned attempt recorded the documented way publishes cleanly. An unknown folder under builds/<t>/ gets a refusal naming the file and the rule.

## Risk or cost
Small.

## Visual change
No
