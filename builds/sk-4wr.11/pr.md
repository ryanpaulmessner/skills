## Summary

```diff
 coordinator-start --pair --headless --json
   start missing coordinator / chat
-  print reply; return
+  print reply (flushed first: the window reads it)
+  name newly started tabs "coordinator" and "chat"
+  (reused terminals: no Herdr calls)
```

Tickets: sk-4wr.11

## Evidence

- **Before:** a headless pair start on 2026-12-17 left chat in a tab named "skills / 3". Two new CLI tests failed: the fake app recorded no renames for a fresh pair or for a new chat beside a live coordinator.
  **After:** all 58 coordinator-start tests pass, including the one-line JSON reply, reuse, app unavailable and rejected renames. With a fake app stalled five seconds, the JSON line arrived while the process was still running and the command still exited 0.
- `python3 scripts/check.py`: 0 errors. `python3 -m unittest discover -s skills/dispatch/scripts`: pass.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Narrow

Naming runs after the reply is flushed, so it can keep the process (and the repo lock) alive up to the helper's existing two-second bound. A caller that waits for exit rather than the line waits that much longer.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
