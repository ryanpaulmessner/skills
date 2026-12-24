## Summary

Gates stop leaving thousands of dead processes behind while they run, and a timed-out or cancelled gate no longer leaves processes running in their own session. On 2026-12-21 five gates at once left about 14,000 `git <defunct>` processes and hit the machine's process limit, so other gates failed to fork.

```diff
 closeout.py  gate supervisor (Linux)
-  reap only the gate's process group, only after the gate exits
+  every poll: waitpid(-1, WNOHANG) reaps adopted orphans; the gate's own status is kept for Popen
 closeout.py  on kill, or on exit after cancel
+  SIGKILL every child the supervisor holds and repeat until waitpid reports none
+    (reaches descendants in their own session, which the group kill misses)
 GATE_TRANSITIONS
+  running|draining|killing --cancelled exit--> done  (effect: sweep)
```

Tickets: sk-xr6.72

## Evidence

- **Before:** a test gate orphaning 250 short-lived children left 250 zombies under the supervisor while it ran. A cancelled gate's detached child and grandchild both survived.
- **After:** 0 of 250 zombies during the run and none after; the gate's exit status (37) is preserved. Both detached processes are gone after cancel, whether the gate handles TERM (exit 23) or needs SIGKILL (137).
- The existing timeout, group-kill, grace, cancellation and lock tests pass unchanged, on Python 3.14 and 3.9.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** every `closeout.py gate` and `publish` gate run on Linux

A descendant stuck in uninterruptible sleep would now hold the supervisor until it dies, instead of being left behind.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
