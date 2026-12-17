---
id: sk-nda.8
title: "closeout.py: a coordinator's own small change (no build) can be published and cleaned up with the same checks"
type: task
status: closed
priority: 2
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 48. Live: sk-nda.12 (pull request 50) was prepared with 'launch.py prepare --self', published with closeout.py publish (six ok lines, body and gates checked) and retired with closeout.py retire (no terminal steps; worktree and branch removed, ticket closed)."
---

## Incident
2026-12-13: pull requests 43 (three-line message fix) and 46 (README at epic close) were made by the coordinator directly in a worktree. closeout.py refuses them (no loop record), so body checks, gates, push, pull request and the cleanup after merge were typed by hand again; pull request 43's worktree and branch were removed by hand.

## Build
A way to record a coordinator-authored change so publish and retire work on it: for example 'launch.py prepare <ticket> --self' writing a loop record with no terminal, and closeout.py treating a missing Terminal as nothing to remove when the record says so. Gates stay required.

## Acceptance
- [ ] Tests: publish and retire on a self-authored record; a build record with a missing Terminal still refuses
- [ ] One real coordinator change published and retired with it
