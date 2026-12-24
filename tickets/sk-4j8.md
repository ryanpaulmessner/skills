---
id: sk-4j8
title: "Put a time limit on gate commands so a hung test cannot hold the gate lock"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 176: closeout gates run with a 30-minute default limit (--gate-timeout) and kill their process group; launch.md puts timeout inside shared locks."
kind: break_fix
---

## For you
A check that hangs during close-out or a build's gate run can stall every build in a repo for hours. Today one stuck docket-window test held docket's shared gate lock for 11 hours, and every docket build queued behind it.

## Why now
2026-12-18: docket-chat (t2hd) reported a hung `cargo test -p docket-window` gate. Docket briefs wrap each gate as `flock <scratchpad>/gate.lock nice -n 19 … cargo test …`, with no timeout. The test never exited, so the lock was never released, and all docket builds waited behind it for 11 hours. `closeout.py`'s `run_gates` also runs each gate command (`sh -ec <command>`) with no time limit, so a hang during publish has the same effect.

## Touches
- `skills/dispatch/scripts/closeout.py` `run_gates` (used by `gate` and `publish`): run each gate in its own process group with a time limit, kill the whole group on expiry, and fail with a gate log that names the timeout. Default limit around 30 minutes, with a per-call override (for example `--gate-timeout`).
- `skills/dispatch/launch.md` (brief **Done when**): when a gate takes a shared lock, put `timeout` inside the lock (`flock <lock> timeout <limit> <command>`) so the lock is freed when the limit expires; or give `flock` a wait limit (`-w`) so a waiter fails instead of queueing forever.
- Tests in `test_closeout.py` with a fake gate that sleeps past a short limit.

## Leaves alone
The gate commands each repo chooses, and docket's own scripts.

## How to check
A unit test where a gate runs `sleep` past a 1-second limit: `closeout.py gate` fails within the limit, the sleep process is gone (process group killed), and the gate log says it timed out. A normal gate still passes.

## Risk or cost
Low. A limit that is too short fails slow but healthy suites; the override covers that.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
