## Summary

When whatever started a gate is cancelled or killed, the gate's commands stop with it. A gate killed with its caller never leaves a passing receipt. The runner treats an outer timeout as result unknown and never replays it, so a gate that outlived its caller was invisible load, or wrote results after the caller gave up. Foreman's coordinator found this in fm-0v5.7. It needed fixing before the runner drives builds live.

```diff
 closeout.py run_gate   (gate, publish, regate, tip-merge)
   gate commands in their own process group; timeout and 2 s kill grace unchanged
+  a supervisor outlives a caller-group kill long enough to cancel and reap the gate group
+    forwards SIGTERM, SIGINT, SIGHUP; Linux parent-death signal when the caller can't forward
+    lifecycle as a transition table with a pure gate_step; the executor sends the signals
+  supervisor PID recorded under the existing per-ticket lock before the command starts
+    gate/publish while it cleans up      → refused, naming the supervisor PID
+    first gate/publish after a killed run → reports the interrupted run and refuses once
+    no receipt is ever written for an interrupted run
```

On macOS, which has no parent-death signal, a SIGKILL of the caller is caught only by the refusal on the next run. `closeout.md` records this; it wasn't tested on macOS.

Tickets: sk-xr6.40

## Evidence

Scratch probe with a real `closeout.py gate`. The gate ran `sleep 60`. Each signal was sent from outside the caller's group, and `/proc` was checked for live processes:

```text
signal target          before: gate / child alive   after: gate / child alive   next gate
caller SIGTERM         yes / yes                    no / no                     allowed
caller SIGKILL         yes / yes                    no / no                     refused, supervisor PID
caller group SIGTERM   yes / yes                    no / no                     allowed
caller group SIGKILL   yes / yes                    no / no                     refused, supervisor PID
```

- **Before:** the next gate ran in all four cases while the old group was still alive. The SIGTERM test failed with `cancelled gate survived`. The SIGKILL marker test failed because the retry returned 0, not 2.
- **After:** eight real-process CLI tests pass. They cover:
  - SIGINT
  - a stubborn child with its output redirected
  - publish refusing while the supervisor holds the lock
  - the refusal after cleanup

  No interrupted run left a `gates.json`.
- **Gates:** all three pass at 0fbeee0:
  - `scripts/check.py`
  - the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** gate runs

After a killed run, the next gate refuses once. Run it again to gate fresh.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
