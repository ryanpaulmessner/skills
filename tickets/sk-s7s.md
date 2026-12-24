---
id: sk-s7s
title: "Builds start with no GitHub credentials"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #254"
stage: "end"
---

## For you
Build sessions start with no GitHub credentials, so "builds never push" holds because they can't, not because a hook stops them. Coordinators keep pushing and opening pull requests as now.

## Why now
Owner picked this from the landscape survey (sk-q-cacf382fabb91896, item 5); Symphony and Copilot's agent work this way.

## Touches
launch.py's build environment (no GH_TOKEN or gh config, no SSH agent for pushes to GitHub), and the guards that currently refuse build pushes (kept as a second line).

## Leaves alone
Coordinators' credentials; fetching (builds still read origin through the local checkout).

## How to check
In a build terminal, gh auth status reports not logged in and git push to origin fails for lack of credentials; the build still runs its gate and commits. A coordinator in the same worktree can still push. A launch.py test checks the build environment.

## Risk or cost
Small to medium: anything a build legitimately reads from GitHub (pull request JSON) must move to the coordinator.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
