---
id: sk-xr6.21
title: "Factory edge review → close-out for research tickets"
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
close_reason: "Merged in PR 330: research builds get their own edge in the factory and retire"
stage: "end"
---

## For you
A research build's stage log ends on the factory graph after you accept its results: review → close-out → end, with no off-graph step.

## Why now
Owner pick A on sk-xr6.18 (sk-q-6654e51cfa577617), 2026-12-19. sk-1fi's retire --review leaves the log at review because no edge exists.

## Touches
factory/factory.yaml: edge review → close-out, limited to research tickets (an x-house condition the checker validates). scripts/check_factory.py and its test. The stage-log model and mutants. launch.py FACTORY_STEPS: a research accept step. closeout.py: on docket's Accept notice, retire for a research ticket logs review → close-out → end. closeout.md Research results.

## Leaves alone
The code-build path; docket's review.

## How to check
A CLI test: a research build retired after Accept ends with review → close-out → end, all allowed. A code build can't take the edge (check_factory refuses it, or the stage is logged off-graph). The model check and mutants pass.

## Risk or cost
Small. A factory edge change, approved by the owner's pick.

## Visual change
No

## Notes
- 2026-12-21 user: [instruction 47308bc1760d] Owner (2026-12-21 21:02 UTC, owner-chat): pause all build sessions, "Stop everything". Stop this ticket's build where it stands (a --stop could not resolve a single live build terminal for it; t30j / t3vb / t3vd carry these labels); do not continue, send back, relaunch or launch anything new until the owner says to resume. Desktop load average is 48 and the Omarchy menus have stopped responding.
- 2026-12-21 user: [instruction 47308bc1760d acting] stopping
- 2026-12-21 user: [instruction 47308bc1760d done] build t3vb interrupted (esc, stopped) and now idle; its gate t6fj killed; ticket held on instruction:47308bc1760d
- 2026-12-22 user: [instruction 3d8c4474dab7] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on with this build from where it stopped (resume, or relaunch if its session is gone), within the normal build limit and slot order. The owner did not lower the limit. Watch desktop load: the pause was for load 48 and fork failures.
- 2026-12-22 user: [instruction 3d8c4474dab7 acting] resuming: releasing stop hold, continuing within slot order
- 2026-12-22 user: [instruction 3d8c4474dab7 done] stop hold released; resume slot asked (docket slot ask sk-xr6.21 resume, place 1); build t3vb continues its round on the grant
