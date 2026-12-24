---
id: sk-3yv
title: "dispatch: record a coordinator takeover with docket doc takeover"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 198: closeout.md and recovery.md tell the coordinator to run docket doc takeover <ticket> before doing a gone build's work itself (sent-back fix, publish conflict after the build ended, stopped build's close-out)."
stage: "end"
---

## For you
When a coordinator takes over a ticket whose build terminal is gone, docket shows that ticket as the coordinator's build. Until now it showed `claimed, nothing running`. Examples are fixing a sent-back PR itself or finishing a stopped build's close-out.

## Why now
docket PR #374 (docket-f9v) adds `docket doc takeover <ticket-id>`. Run it from the coordinator's own terminal, with HC_TERMINAL_ID set. It writes `- Taken over: <RFC3339 UTC> by coordinator <address>` into `builds/<id>/loop.md`, and docket then reads the ticket as that coordinator's build. It refuses unless the terminal is a live `role=coordinator`, the ticket is in_progress and the ticket hasn't already been taken over. This session's `docket check` has warned `claimed, nothing running` for tickets the coordinator finished itself. sk-xr6.4 is one, while PR 197 is in review.

## Touches
- `skills/dispatch/recovery.md` and `closeout.md` (Sent back, finishing a stopped build): run `docket doc takeover <ticket>` when the coordinator takes over the work.
- Any dispatch script that writes those loop fields, if one exists. Otherwise prose only.

## Leaves alone
docket itself. Builds that are still live.

## How to check
- After docket #374 is merged and installed: take over a sent-back or stopped ticket, run the command, and see `docket check` stop warning `claimed, nothing running` for it.
- `python3 scripts/check.py` and the dispatch unittest gates pass.

## Risk or cost
Low. Prose and record only.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
- 2026-12-18 user: docket-f9v merged as docket#374 into feat/docket-dnc.37.3-split-desk (not main); install underway. Release when t2j6 confirms the install receipt is published.
