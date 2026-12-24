---
id: sk-tbe
title: "Reviewed reports keep blocking turn end until the pull request opens"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in PR 150: publish records the reviewed report in the loop, so the turn-end hook stops listing reviewed builds"
---

## For you
A coordinator that has read and reviewed a build's report is not stopped again and again for it while its publish is still on the way.

On 2026-12-17 sk-s2a's round-2 report was reviewed; its publish then waited on another publish (main moving, then the closed-tickets lock, sk-h4m). Until a pull request opened, the turn-end check (`stalled-go.py`, from `go-state.py`'s `unreported`) blocked every stop with "Unreported builds: sk-s2a … Read each report and review the build", five times. go-state.py says so itself: "The loop names the current round's file but records no acknowledgement." It also happened with sk-e21's publishes.

Fix: `closeout.py publish` (at its first step, `check_publish`) appends one line to the loop record, `- Reviewed: <report path> at <stamp>`, and `unreported` skips a ticket whose loop names the current report as reviewed. A new round (a new report path) surfaces again. No separate command; publish is when the coordinator has accepted the report.

## How to check
With fakes: a stopped build with a current report is listed; after `publish` starts and fails at push, it is no longer listed; after `launch.py round` writes a new report path and that report exists, it is listed again. Docket's loop reader accepts the new line (check in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME).

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
