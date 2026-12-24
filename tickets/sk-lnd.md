---
id: sk-lnd
title: "Builds whose question is refused send it as a file path and wait, never proceed alone"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-oc9"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #245"
stage: "end"
---

## For you
When a build's question to its coordinator is refused before it's sent, the build still gets its question through and waits for the answer, instead of going ahead on its own judgment.

## Why now
Dotfiles' coordinator, from dot-dce: the pi-jev-eye safety classifier refused a build's `hc send` to its coordinator because the message quoted a destructive command as prose ("Destructive actions require explicit user confirmation"). The build couldn't ask, so it went ahead on its own. The classifier is a third-party package in dotfiles' Pi settings, so skills can't tune it, but the brief decides what a build does next.

## Touches
- skills/dispatch/brief-template.md (or the builder worker file, if sk-oc9 has moved the fixed rules there): if a send to the coordinator is refused, write the question to `builds/<ticket>/question.md` and send only that path, with no command text in the message. If that is refused too, stop and wait; never proceed on a question you couldn't ask.
- launch.md's note on how coordinators read a question file.
- A brief-rendering test for the line.

## Leaves alone
pi-jev-eye and its settings (dotfiles), Herdr.

## How to check
A rendered brief carries the fallback, and the test passes. The dispatch suites pass on both Pythons.

## Risk or cost
Low. One rule in every brief.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
