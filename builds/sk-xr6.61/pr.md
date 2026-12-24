## Summary

`closeout.py gate` and `publish` now wait up to three minutes for the main checkout lock instead of giving up after five seconds. On 2026-12-21 that five-second limit failed two publishes after their gates had passed, and two gate runs, each time because a launch held the lock for a minute or more. Each failed publish cost a full gate rerun.

```diff
 closeout.py gate | publish     main checkout lock
-  busy -> "main checkout lock busy after 5s; retry"
+  busy -> "waiting for main checkout lock", proceeds when free
+          still busy after 180s -> "main checkout lock busy after 180s; retry"
+  DISPATCH_GIT_LOCK_TIMEOUT=<seconds> overrides the wait for these two commands
```

- Every other caller keeps five seconds: launch, resume, fallback, round, `sync-main.py` and the other close-out commands still refuse quickly.
- Only the wait changes. The lock, the order locks are taken in and where they are released are the same.
- The notice does not say who holds the lock: the directory lock records no holder.
- The launch side was not narrowed. `prepare` needs one consistent snapshot from its branch checks through registering the worktree, and `start` already releases before it confirms startup; the build report gives the reasoning.

## Evidence

Nothing to try by hand: it shows only under lock contention.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_waits_past_five_seconds` failed with `main checkout lock busy after 5s; retry` while another process held the real lock in a scratch repository.

  **After:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k main_checkout` passes 3 tests: gate and publish both proceed after a seven-second holder and print one wait notice; gate refuses at a 0.2-second limit without running its command while the lock stays held.

Not verified: the default 180-second expiry in real time; the same path ran with the short configured limit.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

A gate or publish can now sit for up to three minutes behind a busy checkout before refusing; it never proceeds without the lock.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
