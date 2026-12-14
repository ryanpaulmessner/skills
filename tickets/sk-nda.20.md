---
id: sk-nda.20
title: "closeout.py retire removes the scratch and test terminals a build started, not only its children"
type: task
status: closed
priority: 3
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 60. Real retire of this ticket removed the build terminal and its labelled scratch terminal (see the remove_terminals line); no terminal labelled for the ticket remains. 148 dispatch script tests pass."
---

## Incident
2026-12-14: after sk-s2q and sk-nda.19 the coordinator removed 14 finished terminals by hand (t1bq, t1bs, t1bt, t1c2 from the probe; t1cj..t1cv from the fresh-session tests), and found two more from sk-nda.11 a day later, one still labelled role=coordinator and so listed as a coordinator. Builds may not remove terminals; retire removes only the build's terminal and its recorded children, and scratch terminals started in other spaces have no parent.

## Build
- brief-template.md: a build labels every terminal it starts with ticket=<id> and scratch=1 (one line).
- closeout.py retire: after the build terminal, remove every finished terminal labelled with that ticket and scratch=1; refuse (one line) if one is still live; never touch a terminal without both labels.

## Acceptance
- [ ] Tests with fake hc: labelled finished terminals removed, live one refuses, unlabelled untouched
- [ ] One real retire leaves no terminal for the ticket in 'hc ls --all --label ticket=<id>'
