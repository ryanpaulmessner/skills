---
id: sk-77o
title: "publish gives up on the main checkout lock after 5 seconds"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-21
close_reason: "Merged in PR 325: lock waits and timeouts name the holder"
stage: "end"
---

## For you
A publish that reaches its push while another dispatch command holds the main checkout lock waits until the lock frees, instead of failing after its gates already passed.

## Why now
2026-12-19: publish sk-rjs passed all five gates, then failed at push with 'main checkout lock busy after 5s; retry', because the coordinator had just sent a fix round (launch.py round sk-qpu). Rerunning publish reused the pass and opened PR 253.

## Touches
skills/dispatch/scripts/closeout.py (the push step's lock wait: a longer bounded wait, e.g. 120s, printing who holds it), its test.

## Leaves alone
The lock itself and what takes it.

## How to check
Test: with the lock held for 10 seconds by another process, publish's push waits and succeeds; held past the bound, it fails naming the holder.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-21 user: 2026-12-21 coordinator t5c8: claimed for the existing build t404 (inherited; report at 99a20fd, no PR, conflicts with main). sk-xr6.61 already gives main a 180s lock wait; merge round narrows this to naming the lock holder. Review follows its report.
