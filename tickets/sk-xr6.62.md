---
id: sk-xr6.62
title: "A publish fails after its gates pass when main moves twice, and each rerun repeats a 20-minute gate run"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 312 at f996a11: publish absorbs up to three base moves (--max-base-moves), re-gating each merged head; refusals print the rerun command; seven gates passed at the published head."
stage: "end"
---

## For you
A publish that passes its gates gets its pull request opened even when main moved more than once while it ran. Today `closeout.py publish` absorbs one base move, re-gates, and on a second move stops with `base moved; sync and recapture`. On 2026-12-21, with gate runs near 20 minutes and a merge every 15 to 30 minutes, the publishes for sk-xr6.27, .38 and .40 each passed their gates three or four times over about two hours without ever pushing.

## How to check
- A test moves the base twice during one publish: the publish still ends with a pushed branch and a pull request, or stops only when the same publish has been overtaken a bounded number of times, and says how many.
- Decide and record which is right: keep re-merging and re-gating until the base holds still (bounded), or push once gates passed on a head that merges cleanly with the newer base and let the pull request show it is behind. The merge guard's rules for an approved head stay as they are.
- The refusal, when it still happens, names the command to rerun.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: third case. sk-xr6.38 republish (repub5-38) merged one base move, re-gated, then refused at push with 'base moved; sync and recapture' because PRs 307 and 308 merged during its gates. Cost: one full seven-gate cycle (~35 min) plus a rerun.
- 2026-12-21 user: 2026-12-21 coordinator t5c8: fourth case. sk-xr6.54 republish (repub-54) merged one move (818a106), re-gated nine gates, then refused at push because PR 309 merged meanwhile. Rerun as repub2-54.
