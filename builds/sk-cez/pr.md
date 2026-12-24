## Summary

Dispatch writes home-folder paths as `~/…` in the records it creates: briefs, loop records, round evidence and `Reviewed:` stamps. This repo is public, so build records shouldn't carry the full home path, and the repo check shouldn't need a hand scrub after each build. Saved paths are expanded before use, so records with either form still work.

```diff
 launch.py (prepare, start, round, resume, restart)
-  Worktree: /home/<user>/dev/utils/<build>
+  Worktree: ~/dev/utils/<build>
 loop_record.py update        shortens known path fields in older records
 closeout.py review stamp
-  Reviewed: /home/<user>/…
+  Reviewed: ~/…
 readers                      expand ~ before use; paths outside home and free-text notes unchanged
```

Tickets: sk-cez

## Evidence

- **Before:**
  - a launch with a fake home wrote an absolute Worktree path
  - `loop_record.py update` kept an absolute report path
  - instruction targeting refused a `~/work` loop
  - close-out wrote an absolute review stamp
- **After:**
  - the regression test prepares and starts a build, then runs the real `scripts/check.py` on the scratch checkout's tracked records
  - the test runs the generated checkout command with a space in the path
  - the 12 focused cases pass, and an absolute path outside home is kept as it is
- Gates at f0d25a2: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

Pasted paths in free-text fills or notes aren't rewritten. The repo check still catches them.

No Try it: it shows in the next build's records.

## Merge Danger

**Door:** two-way

**Blast Radius:** dispatch records

Readers accept both absolute and `~/` paths, so existing records keep working.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
