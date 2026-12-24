---
id: sk-cez
title: "launch.py and loop_record write ~ paths in build records, so the home-path check passes in the main checkout"
type: bug
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-3du
labels: []
created: 2026-12-19
closed: null
close_reason: null
stage: "review"
---

## For you
The skills check passes in the main checkout without hand edits, and build records never hold the home path, committed or not.

## Why now
After sk-3du merged, python3 scripts/check.py in the main checkout reported 2 errors. builds/sk-4wr.3/loop.md and builds/sk-73e/loop.md are tracked records that dispatch had updated locally with absolute worktree and checkout paths. The coordinator rewrote them by hand. Untracked loop.md and brief.md files (sk-2vn, sk-a8h and others) hold the path too. publish and records scrub on commit, but every local update to a tracked record trips the check until then. Dotfiles raised the same thing for briefs and reports.

## Touches
- launch.py brief fills and loop_record.py: write paths under the home folder as ~/… (expand where a path is used).
- The report template's paths, the same way.
- Tests with a fake HOME.

## Leaves alone
The check itself and the publish/records scrub (keep both as backstops).

## How to check
A new launch's brief.md and loop.md, and a loop_record update, contain no home prefix. check.py passes in the main checkout after a launch. The dispatch suites pass on both Pythons.

## Risk or cost
Low to medium: every place that reads a path back from loop.md must expand ~. Grep for readers.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-21 user: [instruction fbb1f92022f1 stop round 3 terminal t35r] Owner (2026-12-21 21:02 UTC, owner-chat): pause all build sessions, "Stop everything". Interrupt this build where it stands; do not continue, send back, relaunch or launch anything new in this repo until the owner says to resume. Desktop load average is 48 and the Omarchy menus have stopped responding.
- 2026-12-21 user: [instruction fbb1f92022f1 acting] checking t35r
- 2026-12-21 user: [instruction fbb1f92022f1 paused] t35r state=live status=None held: stop not confirmed
- 2026-12-21 user: [instruction fbb1f92022f1 done] lookup 2026-12-21: t35r is a bare shell prompt (pi session no longer running; earlier 'fork failed: resource temporarily unavailable' on some), no child gate terminals, no skills gate processes; ticket held on instruction:fbb1f92022f1
- 2026-12-22 user: [instruction c1f0a5b2d55a] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on with this build from where it stopped (resume, or relaunch if its session is gone), within the normal build limit and slot order. The owner did not lower the limit. Watch desktop load: the pause was for load 48 and fork failures.
- 2026-12-22 user: [instruction c1f0a5b2d55a acting] resuming: releasing stop hold, continuing within slot order
- 2026-12-22 user: [instruction c1f0a5b2d55a done] stop hold released; review verdict still blocks publish until the installed docket reads ~/ records (docket-nwi.42 merged in PR 508, not yet installed); now held on sk-xr6.73, which docket installs wait on
- 2026-12-23 user: [instruction 76d99383a67f] Owner (2026-12-23, owner-chat) about pull request 256: "256 is still hanging out not being tracked by docket for skills". Please recheck the hold on sk-cez: its reason looks out of date. It says the installed docket predates docket-nwi.42. The desktop install receipt is now 12579cc5, which contains pull request 508, and docket contract runs. If you agree the review risk is cleared, stop waiting on sk-xr6.73 and move this forward. What it still needs: the round 3 head f11dede9 was never pushed (256 is still at c475028d), and it conflicts with main in launch.py, test_closeout.py and test_go_state.py, checked with git merge-tree. Pull request 350 also changes launch.py, so do the merge round after 350 merges, in slot order. The recorded owner approval covers c475028d only, so the new head needs a fresh Approve. If the hold should stay, correct its reason.
- 2026-12-23 user: [instruction 76d99383a67f acting] rechecking sk-cez hold; merge round after PR 350 merges
