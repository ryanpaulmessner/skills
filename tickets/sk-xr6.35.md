---
id: sk-xr6.35
title: "Retire a spec build whose ticket became the epic"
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
closed: 2026-12-22
close_reason: "Merged in PR 323: retire --spec-epic for a spec build whose ticket became the epic"
stage: "end"
---

## For you
After a spec PR merges, its build retires cleanly even when to-tickets turned the spec ticket into the epic. The epic stays open for its children.

## Why now
2026-12-20, docket coordinator, docket-p9m.19:
- 'closeout.py retire T --keep R --waits-on CHILD' fails at the ticket step, because docket refuses a hold on an epic ('hold requires a ready approved ticket').
- '--close' would close the epic.
The coordinator removed the worktree and deleted the merged branch with -d by hand.

## Touches
closeout.py retire: when the ticket is an epic whose open children came from this build's spec, clean up the worktree, branch and terminal, end the stage log, skip the hold and leave the epic open. Detect this from docket's type and children, or use an explicit flag; pick one and justify it. closeout.md's spec close-out step.

## Leaves alone
Docket's hold rules.

## How to check
A CLI test: a spec build whose ticket is now an epic with open children retires; its worktree and merged branch are gone; the epic is still open with no hold; the stage log ends on the graph. A code ticket's retire is unchanged.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: claimed for the existing build t4tw (inherited; report at d152f3e/fa03cd4, no PR, conflicts with main in closeout.py and closeout.md). Merge round sent; review follows its report.
- 2026-12-21 user: [instruction b400fb256641 stop round 2 terminal t4tw] Owner (2026-12-21 21:02 UTC, owner-chat): pause all build sessions, "Stop everything". Interrupt this build where it stands; do not continue, send back, relaunch or launch anything new in this repo until the owner says to resume. Desktop load average is 48 and the Omarchy menus have stopped responding.
- 2026-12-21 user: [instruction b400fb256641 acting] checking t4tw
- 2026-12-21 user: [instruction b400fb256641 paused] t4tw state=live status=None held: stop not confirmed
- 2026-12-21 user: [instruction b400fb256641 done] lookup 2026-12-21: t4tw is a bare shell prompt (pi session no longer running; earlier 'fork failed: resource temporarily unavailable' on some), no child gate terminals, no skills gate processes; ticket held on instruction:b400fb256641
- 2026-12-22 user: [instruction 278a26851df7] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on with this build from where it stopped (resume, or relaunch if its session is gone), within the normal build limit and slot order. The owner did not lower the limit. Watch desktop load: the pause was for load 48 and fork failures.
- 2026-12-22 user: [instruction 278a26851df7 acting] resuming: releasing stop hold, continuing within slot order
- 2026-12-22 user: [instruction 278a26851df7 done] stop hold released; republish of PR 323 (merge 8c0fdd2) queued after sk-zss.6
