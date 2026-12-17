## Summary

On tmux 3.8, a pane kept open after its program exits (`remain-on-exit`) reports an empty `#{pane_pid}`. devserve's tmux backend compared that empty value with the PID it recorded at launch, decided the window was someone else's, and refused every `down`, `ls` and cleanup on a stopped preview.

```diff
 owned_window(entry, window)
-  same name, PID, server, token?
+  same name, server, pane id, token?
+  PID matches, or the pane is dead and reports no PID
   otherwise: "tmux window identity changed; refusing to touch it or its database"
```

The pane id is recorded at launch and survives exit. Entries written before this change have no pane id and keep the other four checks.

## Evidence

- **Before:** `DEVSERVE_INTEGRATION=1 python3 -m unittest discover -s skills/devserve/scripts` on this machine: 43 tests, 29 failures, all in the tmux suite, all with the identity error.
  **After:** 44 tests, OK. The build ran it twice and the coordinator ran it a third time on the branch. No devserve units, test databases or previews remained afterwards.
- New test `test_exited_pane_keeps_ownership_until_drop` stops a worker from outside, then lists and drops it. It failed before the fix with the identity error.
- Negative control, in a scratch copy that was then deleted: with the window and socket checks disabled, `test_foreign_window_is_not_killed` and `test_wrong_socket_cannot_drop_live_preview` both fail, so the suite still detects a missing guard.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 26 pass. `python3 scripts/check.py`: 0 errors.

**Not verified:** macOS and tmux older than 3.8 were not run. The tmux version of the earlier passing run (sk-99j) was not recorded.

## Merge Danger

**Door:** two-way

**Blast Radius:** tmux previews

Only the tmux backend changes; the systemd backend, which Linux uses by default, is untouched. The PID check is relaxed only for a dead pane that reports no PID, and name, server, pane id and token must still match.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
