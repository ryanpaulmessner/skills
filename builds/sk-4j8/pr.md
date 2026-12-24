## Summary

A gate that hangs can no longer stall builds for hours. `closeout.py gate` and `publish` now run each gate command in its own process group with a time limit: 30 minutes by default, set with `--gate-timeout <seconds>`. When the limit expires, the whole group is killed and the gate fails with a log saying it timed out.

```diff
 run_gates
-  run('sh', '-ec', command)            # no limit
+  run_gate(command, tree, timeout)
+    Popen(sh -ec command, start_new_session=True)
+    on timeout: killpg SIGTERM → 2s grace → killpg SIGKILL
+    raise TimeoutExpired → gate-fail-N.log "exit: timeout after <limit>"
 launch.md  Done when
+  gate that takes a shared lock → flock <lock> timeout <limit> <command>; flock -w for waiters
```

`gates.json` is unchanged. Killing the group also kills `flock`, so a lock held by a gate is released.

Tickets: sk-4j8

## Try it

```sh
python3 skills/dispatch/scripts/closeout.py gate <ticket> --gate-timeout 2 --gate 'sleep 120'
```

You should see it fail in about 2 seconds with "timed out after 2.0 seconds". The gate log says `exit: timeout after 2s`, and `pgrep -af '^sleep 120$'` finds nothing.

## Evidence

- **Before:** on 2026-12-18 a hung `cargo test -p docket-window` gate under `flock` held docket's gate lock for 11 hours. `run_gates` had no limit either.
  **After:** the scratch run above exited with code 1 after 2.20s and left no sleep process behind.
- New tests:
  - `test_gate_timeout_kills_process_group`: a spawned `sleep 60` child is dead.
  - `test_publish_gate_timeout`
  - `test_gate_timeout_rejects_non_positive`: refused with exit 2.
  - `test_gate_timeout_sigkills_stubborn_group`: a group that ignores SIGTERM still dies.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python (551 OK) and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Every repo's `closeout.py` gates now stop after 30 minutes. A healthy suite that runs longer than that fails until it is given `--gate-timeout`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
