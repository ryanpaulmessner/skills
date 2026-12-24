---
id: sk-xr6.82
title: "Gate timeout runs while the gate is queued for a slot, so a long queue fails gates that never ran"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 338: a gate timeout starts only once it holds a gate slot."
stage: "end"
---

## For you

A gate that waits in a queue for a gate slot no longer times out before it has run a single check; the timeout counts only the time the checks actually run, and you can see the queue position while it waits.

**What happened**

`closeout.py gate` and `publish` start the gate timeout at `proc.communicate(timeout=…)` (closeout.py ~202, default 1,800 s; docket passes 3,300 s). In docket, each gate command is wrapped by `scripts/gate_slot.py`, which waits for a machine-wide gate slot (FIFO admission, docket-nwi.38) before running the check. The wait counts against the timeout, so on 2026-12-21 a docket gate spent its whole 3,300 s queued without running a check, and on 2026-12-22 a rerun queued for more than 34 minutes. The wrapper's stdout and stderr are captured, so the coordinator can't see the queue position. Raised by the docket coordinator (t5cg).

**Wanted**

- Give admission its own wait policy, separate from the execution timeout. The execution timeout starts on an explicit slot-acquired signal from the wrapper; a gate command with no wrapper starts it at once, as today.
- Cancellation (kill, SIGTERM, base move) still works while a gate is queued.
- Queue positions are streamed live to the gate terminal instead of only appearing in captured output.
- Agree the signal's shape with the docket coordinator, since `gate_slot.py` lives in docket; any docket change is a docket ticket.

## How to check

- CLI test with a fake wrapper that waits longer than the execution timeout before signalling slot acquired, then runs a quick check: the gate passes. The same fake that runs past the timeout after the signal fails with the timeout.
- A queued gate is cancelled cleanly by SIGTERM, leaving no children.
- Queue position lines appear in the gate terminal while it waits.

## Visual change

No
