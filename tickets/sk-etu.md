---
id: sk-etu
title: "A parked build whose terminal is gone can start another round on its own worktree and branch"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 100 (cb315de); check.py clean and 244 dispatch tests pass on merged main."
---

## For you
A build that was parked with its work committed, and whose terminal has since gone, can be picked up again in the same worktree and branch with one command, instead of being stuck behind 'already attempted'.

## Why now
Docket coordinator t1fx, 2026-12-15: docket-lqi.16 has a parked build (worktree and pushed branch with one commit, report written, terminal long gone) that waited for another branch to merge. That has merged; the next step is a new round: merge the base, rework, re-gate. 'launch.py prepare' refuses ('already attempted; inspect loop.md') and 'closeout.py retire' without a pull request only accepts a branch still at its base SHA. There is no sanctioned way; six more Mac builds (docket-lqi.3, .6, .9, .12, .13, .15) are in the same state.

## Touches
- skills/dispatch/scripts/launch.py: a new command, proposal 'launch.py round <ticket>': allowed only when the loop record exists, its worktree and branch exist and match, the worktree is clean, no live terminal is labelled for the ticket and the recorded terminal is finished or gone, and the build is not a design round. It writes the next brief (docket doc path brief --next) from the template with the same standing rules, the same Design lines re-checked live, a new report path, and a '## This round' slot the coordinator fills; 'fill' and 'start' then work for that round; start applies the same queue and capacity checks, appends the new Terminal, increments Fix rounds and keeps the original Base SHA.
- Say what start accepts as pickup for such a ticket (it is in_progress with no terminal: go-state calls that a stale claim today)
- skills/dispatch/scripts/test_launch.py; closeout.md line on fix rounds ('If its terminal is gone ...') and recovery.md point at the command
- closeout.py: publish and retire read the latest round's report path

## Leaves alone
One writer per worktree. The refusal to relaunch over a live or merely stopped terminal. Design rounds. Retire's rules.

## How to check
- Tests, failing first, real git: after a launched build whose terminal is finished and removed, 'round' then 'fill' then 'start' launches in the same worktree with brief-r2 and a new report path; refused with a live terminal, a dirty worktree, a missing worktree or branch, a design round, or a pick that is no longer approved.
- Then the real one: t1fx runs it for docket-lqi.16 and reports.

## Risk or cost
A second session in a worktree another session still owns would corrupt work; the terminal checks are the safety and must use the same listing rules as launch.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
