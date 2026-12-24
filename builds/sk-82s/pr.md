## Summary

This documents `launch.py resume`, which merged in #171 with its skill text held back. The coordinator now finds the commands for a closed build terminal worth keeping.

```diff
 dispatch/launch.md   launch command block
+  # Resume a finished build's own session in a new terminal
+  python3 "$D/launch.py" resume <ticket>
 dispatch/recovery.md
+  Closed build terminal worth keeping: launch.py resume <ticket>;
+  if already resumed by hand: loop_record.py update <ticket> --terminal <address>
```

Tickets: sk-82s

## Evidence

Nothing to try by hand: these are doc lines for a command already on main.

- **Before:** live writing-for-agents Pi sessions on `anthropic/claude-sonnet-5-5`, reading only `launch.md` and `recovery.md`:
  - Closed build with unsaved work: 0/5 resumed it. Four escalated, and one planned to start agy by hand.
  - Build already resumed by hand: 0/5 recorded the new terminal. All five said the docs give no way to replace it.
  **After:** 5/5 ran `launch.py resume <ticket>` for the first case and `loop_record.py update <ticket> --terminal <address>` for the second.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

Four doc lines.

**Blast Radius:** small

Coordinator recovery guidance only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
