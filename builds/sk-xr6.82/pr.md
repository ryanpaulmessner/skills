## Summary

A gate waiting in docket's queue for a gate slot no longer uses up its execution timeout before any check runs. On 2026-12-21 a docket gate spent its whole 3,300 s queued; on 2026-12-22 a rerun queued for more than 34 minutes. The queue position now shows live in the gate terminal.

```diff
 closeout.py gate|publish
-  one timer from launch: --gate-timeout (1,800 s)
+  wrapper speaks on HOUSE_GATE_ADMISSION_FD:  waiting → progress <line>… → acquired
+    before "waiting": --gate-timeout from launch (unwrapped gates: unchanged)
+    after  "waiting": --admission-timeout (7,200 s), "gate never got a slot within …"
+    after  "acquired": a fresh --gate-timeout for the check
+  progress lines printed live to stderr; the check's own output still captured
 supervisor
+  _supervise_gate_admission (new); _supervise_gate kept as is for publishes started before an update
```

Tickets: sk-xr6.82

## Evidence

- **Before:** a fake wrapper that waited 1.2 s before acquiring failed a 0.8 s gate with `timed out after 0.8 seconds`.
- **After:** it passes. A check that runs past the timeout after `acquired` still times out; a wrapper that never acquires fails with the admission message; SIGTERM and SIGKILL while queued exit cleanly with no children; a gate that never says `waiting` keeps today's timeout; progress lines appear live; a closed or silent pipe never stops the gate. The legacy supervisor call against the new file still records its pid in the lock. 58 focused gate tests pass; a mutation keeping the admission clock after `acquired` was caught.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.
- **Docket side:** docket's `scripts/gate_slot.py` speaks this protocol in docket-nwi.50 (agreed with the docket coordinator; needs the owner's Go). Until it lands, nothing writes to the pipe and every gate behaves as today.

## Merge Danger

**Door:** two-way

**Blast Radius:** every repo's `closeout.py gate`, `publish` and `regate` runs

Gates whose command never writes to the admission pipe keep today's timing.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
