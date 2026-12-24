---
id: sk-xr6.61
title: "The main checkout lock gives up after 5 seconds, so launches make gates and publishes fail"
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
close_reason: "Merged in PR 309 at 175f8bf: closeout.py gate and publish wait up to 180s for the main checkout lock (DISPATCH_GIT_LOCK_TIMEOUT overrides); other callers keep 5s; five gates passed at the published head."
stage: "end"
---

## For you
A gate or publish that needs the main checkout lock while a launch holds it waits for the lock instead of failing. Today it gives up after 5 seconds with `main checkout lock busy after 5s; retry`. On 2026-12-21 that failed two publishes after their gates had passed (sk-xr6.38, sk-xr6.27; each rerun cost a full gate run) and two gate runs of the sk-xr6.50 build, all while the coordinator's own `launch.py go` or `start` held the lock for a minute or more.

## How to check
- A test holds the lock for longer than 5 seconds in another process; `closeout.py gate` and `publish` wait and then proceed, printing that they are waiting and who holds it if known.
- The wait is bounded (minutes, not forever) and the refusal after that bound still says to retry.
- `launch.py prepare` and `start` hold the lock only for the steps that need it, if that can be narrowed without changing their order; otherwise say why not.

## Visual change
No
