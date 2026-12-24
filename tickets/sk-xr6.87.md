---
id: sk-xr6.87
title: "Stuck-review round starts on an out-of-credit Fable and then loops"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: 2026-12-23
close_reason: "Merged in PR 346 at cbffe10; regated and approved at e491498"
stage: "end"
---

A round past the stuck-review limit starts on the newest Fable even when Anthropic is out of credit. When that build fails, dispatch has no way to continue it. Docket's coordinator hit this on docket-1ph.4 (2026-12-23). Every Anthropic model, `claude-fable-5-2` included, was already marked in `limited.json` for `credit balance is too low`. `launch.py round` still asked for a `step_up` slot and started Pi on Fable. The terminal failed at once on the same error.

**Cause.** In `launch.py`, the stuck branch picks `fallback.newest_fable(...)` without consulting `fallback.limits()`. The Sol → Astra step-up just below does check its target and stays on the current model when the target is limited.

**The loop after the failure.** Once the step-up terminal is gone, no command moves forward:
- `fallback` stops with `inspect stopped build`: the closed terminal's session has no readable provider error.
- `resume` refuses, because the slot was granted to `step_up`, not `resume`.
- `docket slot ask resume` reports a slot already granted, then later that it already waits.
- `start` refuses with `already attempted`.
- When the step-up grant expires, docket grants `step_up` again.

## For you

Nothing to do. Today, once Anthropic credit runs out, a build stuck after three fix rounds starts on Fable, fails at once, and loops until its coordinator holds it. With this fixed, that round runs on the next model that still has quota and says so. Docket's coordinator then continues docket-1ph.4 from its hold.

## How to check

- `cd skills/dispatch/scripts && python3 -m unittest test_launch -k stuck`. One test marks the newest Fable limited and checks that a stuck round does not start on it. The round says which model it uses instead, and asks for the slot that matches the round it runs.
- A second test covers a `step_up` grant whose terminal is gone and whose round never started. One documented command continues it on an unlimited model, or the command refuses and names the single next step. It does not loop.

## Visual change

No

## Notes
- 2026-12-23 user: [instruction 4bece7e225da] From docket owner chat, 2026-12-23 14:05 EST. The owner asked twice why only 3 of 10 build slots are in use and wants it remedied. Target: the skills merge line. Change: make skills PR 346 (sk-xr6.87) the next regate and merge, ahead of 341 (which conflicts with main) and the unpublished sk-xr6.90 and sk-xr6.73. Then merge the other approved PRs (344, 345, 347, 348, then 341 and 342 once their conflicts are fixed) before starting new publishes. Reason: docket-ys4 (the owner called it urgent) and docket-1ph.4 are held on 346, and sk-xr6.86 (345) holds fm-0v5.23. Tell the docket coordinator when 346 merges so it can restart those two, and foreman when 345 does. Constraints: gates and the exact-head approval check stay as they are; do not interrupt a gate already running. The order is owner chat reading the owner; if something makes it slower, say so on this ticket.
- 2026-12-23 user: [instruction 4bece7e225da acting] Regating PR 346 next; then 344, 345, 347, 348; then 341 and 342 after their conflicts; new publishes after
