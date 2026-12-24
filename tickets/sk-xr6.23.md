---
id: sk-xr6.23
title: "Lesson: parallel PRs on the same dispatch scripts conflict again after every merge"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-22
close_reason: "Merged in PR 327: regate a stale solo build before merge; publishing stays parallel"
stage: "end"
---

## For you
When several open PRs change the same dispatch scripts, they reach main in an order that needs each conflict resolved once, not once per merge. You approve each PR once, not after every resolution.

## Why now
2026-12-19: 27 PRs were open at once, most touching launch.py, closeout.py, closeout.md or the stage-log model. Each approved merge moved main and sent the others back with conflicts. sk-cez and sk-e7g were resolved twice. Every resolution needed a fresh Approve and a full gate rerun (about 20 minutes each), and slots for build fix rounds. Coordinator friction.

## Touches
skills/dispatch: launch.md 'Run in parallel' and closeout.md step 6 or Sent back. Options to decide in the build:
- A publish order: go-state or closeout lists open PRs that share files, and the coordinator publishes them in that order, holding the later ones' publish until the earlier merges.
- A 'merge train' note: after a batch of approvals, the coordinator merges in an order that touches the fewest shared files first, and stops at the first conflict.
- Scope building: brief siblings to stack on a shared integration branch for one area.
Pick one with a drill. No docket change; approval_carried already covers clean base merges.

## Leaves alone
docket's approval rules; Approve after any conflict resolution.

## How to check
A replay of today's PR set (fixture) shows the chosen rule gives fewer conflict resolutions than today's 12+. The guidance is two or three lines.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-21 user: [instruction f122cf921efc] Owner (2026-12-21 21:02 UTC, owner-chat): pause all build sessions, "Stop everything". Stop this ticket's build where it stands (a --stop could not resolve a single live build terminal for it; t30j / t3vb / t3vd carry these labels); do not continue, send back, relaunch or launch anything new until the owner says to resume. Desktop load average is 48 and the Omarchy menus have stopped responding.
- 2026-12-21 user: [instruction f122cf921efc acting] stopping
- 2026-12-21 user: [instruction f122cf921efc done] build t3vd interrupted (esc, stopped) and now idle; its gate retry t6ff killed; ticket held on instruction:f122cf921efc
- 2026-12-22 user: [instruction a4ebd0a4f0d1] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on with this build from where it stopped (resume, or relaunch if its session is gone), within the normal build limit and slot order. The owner did not lower the limit. Watch desktop load: the pause was for load 48 and fork failures.
- 2026-12-22 user: [instruction a4ebd0a4f0d1 acting] resuming: releasing stop hold, continuing within slot order
- 2026-12-22 user: [instruction a4ebd0a4f0d1 done] stop hold released; resume slot asked (place 2); build t3vd reruns its five gates at a2b1068 on the grant
