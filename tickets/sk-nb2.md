---
id: sk-nb2
title: "README for the skills repo, and a rule for keeping READMEs current"
type: task
status: closed
priority: 2
parent: sk-2f2
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "README merged in pull request 15; the owner accepted it as the one he wanted (question sk-q-3bb2167c2c7a37d5, 2026-12-13). The README-at-epic-close rule is in dispatch close-out step 7."
---

## What to build
Ryan, 2026-12-13: "we should add a nice readme to skills; also we should have a rule about updating readme's, maybe not every single small ticket but toward the end of epics".

1. A README.md for this repo, for a person arriving cold: what the house skill set is, how the skills fit together (the flow from idea to merged work), how to install or link them, how to add or change a skill, and the checks.
2. The rule, placed where the workflow will actually apply it: when an epic closes, the coordinator updates the repo's README for what a reader now needs to know; not per ticket.

## Acceptance
- [ ] README.md exists, is accurate against the repo at the commit it lands on, and every command in it was run
- [ ] A reader can find the right skill for a task from the README without opening catalog.toml
- [ ] The README rule is in the skill step where an epic is closed, and scripts/check.py still passes within the always-on budget
- [ ] Ryan reads the README and says it is the one he wanted
