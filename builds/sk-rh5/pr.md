## Summary

Build briefs now tell builds to stop only processes they started, by the PID they recorded, and never by pattern.

```diff
 brief-template.md (standing rules)
   - Never stop or restart herdr-core ... Never interrupt or kill a terminal you did not start. ...
+  - Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`,
+    `killall` or a name pattern: it can kill another session's gate run.
```

**Why:** on 2026-12-19, sk-i4k.2 restarted its own gate run with a broad `pkill -f`. The pattern matched its own shell, and a coordinator gate run for sk-sij was running at the same moment.

Enforcement belongs to dotfiles' shell guard, which Pi's house-guard also runs. The draft for that goes to the dotfiles coordinator.

Tickets: sk-rh5

## Evidence

- **Before:** `test_brief_stops_only_own_processes_by_pid` failed, because the rendered brief lacked the line.
  **After:** it passes.
- `scripts/check.py`: 0 errors. Dispatch suite: 699 tests OK under the current Python and 3.9.

Nothing to try: the change is to brief text.

## Merge Danger

**Door:** two-way

**Blast Radius:** briefs

Every new build brief gains one line.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
