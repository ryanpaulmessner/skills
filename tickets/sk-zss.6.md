---
id: sk-zss.6
title: "Publish decides skip-review after gates, so a routing change can log a review nobody ran"
type: bug
status: closed
priority: 2
parent: sk-zss
blocked_by: []
related: []
supersedes: []
discovered_from: sk-zss.4
labels: []
created: 2026-12-21
closed: 2026-12-22
close_reason: "Merged in PR 320: publish refuses instead of logging a review nobody ran"
stage: "end"
---

## For you
A build that skipped review (a prototyping or personal repo) can still end up with ordinary review stages in its log, with no reviewer having run, if docket's review routing changes between the runner starting the pull request writer and `closeout.py publish` finishing its gates. After this fix publish stops with a clear reason instead of writing stages for a review that did not happen, and the runner table has a path back to review for that case.

## How to check
- `closeout.py gates` calls `review_not_required()` only after the gates pass (closeout.py near line 878). A test changes the fake routing between the start of publish and that read and expects publish to refuse, with no `build -> review` or `review -> publish` rows logged.
- The same test with a failed routing read: publish refuses rather than assuming review happened.
- Runner spec: the two skip rows gain a row from `writing_pr` back to `reviewing` for routing that now needs review; `check_factory` and the stage-log check and mutants pass.
- Reported by foreman's fm-0v5.19 build; foreman rechecks routing just before publish but cannot close the window inside closeout.

## Visual change
No

## Notes
- 2026-12-21 user: [instruction a5c4bd4ceaf3 stop round 1 terminal t61x] Owner (2026-12-21 21:02 UTC, owner-chat): pause all build sessions, "Stop everything". Interrupt this build where it stands; do not continue, send back, relaunch or launch anything new in this repo until the owner says to resume. Desktop load average is 48 and the Omarchy menus have stopped responding.
- 2026-12-21 user: [instruction a5c4bd4ceaf3 acting] checking t61x
- 2026-12-21 user: [instruction a5c4bd4ceaf3 paused] t61x state=live status=None held: stop not confirmed
- 2026-12-21 user: [instruction a5c4bd4ceaf3 done] lookup 2026-12-21: t61x is a bare shell prompt (pi session no longer running; earlier 'fork failed: resource temporarily unavailable' on some), no child gate terminals, no skills gate processes; ticket held on instruction:a5c4bd4ceaf3
- 2026-12-22 user: [instruction 0f0b05bc41fa] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on with this build from where it stopped (resume, or relaunch if its session is gone), within the normal build limit and slot order. The owner did not lower the limit. Watch desktop load: the pause was for load 48 and fork failures.
- 2026-12-22 user: [instruction 0f0b05bc41fa acting] resuming: releasing stop hold, continuing within slot order
- 2026-12-22 user: [instruction 0f0b05bc41fa done] stop hold released; republish of PR 320 (merge c7508a0) restarting serially
