---
id: sk-xr6.90
title: "Continue a limit-stopped build on the same model after reset-limit"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: 2026-12-23
close_reason: "Merged in PR 351 at ec69d30; approved at 17e0d95"
stage: "end"
---

A Pi build stopped by a usage limit has no supported way to continue on the same model once the limit clears. On 2026-12-23 the foreman coordinator hit this after the owner bought credits and they ran `launch.py reset-limit` for that model. `launch.py fallback <ticket>` still answered `no unlimited fallback; propose once: docket question new …`, and appears to re-mark the model limited from the old error still on screen. They had to log a recovery with evidence `hc kill <addr>`, kill the terminal, run `launch.py resume`, and send the continuation by hand.

## For you

Nothing to do. When you top up a provider and the coordinator clears its limit, a build that stopped on that limit continues on the same model with one command. No killing terminals or hand-sent messages.

## How to check

- `cd skills/dispatch/scripts && python3 -m unittest test_launch -k limit_cleared`. Take a live or finished Pi build whose last error is a usage limit on model M, after `reset-limit M`. One documented command continues it on M, redeems the matching slot and sends the continuation. It does not re-mark M from the old on-screen or session error.
- A build whose model is still marked limited behaves as today.

## Visual change

No
