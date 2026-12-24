## Summary

A launch's stage move is logged even when `docket stage` refuses once and accepts a moment later. When it keeps failing, launch prints both of docket's errors before the by-hand commands, so the cause can be found. On 2026-12-19, docket's coordinator hit a design-round launch whose `prepare → design` wasn't logged. The by-hand command then worked, and docket's error wasn't kept.

```diff
 loop_record.py (stage entry)
   docket stage <ticket> <to>
+  nonzero exit → read docket's stage back
+    already <to>  → append the entry, no second write
+    unchanged     → wait 2 s, retry once
+    anything else → stop
 launch.py exit report
+  docket's stderr from each attempt, then the by-hand commands
```

Tickets: sk-xr6.19

## Evidence

- **Before:**
  - a design-round start whose docket refused once logged up to `select → prepare`, then printed a by-hand `--to design`
  - a refusal that persisted lost the first error
- **After:** the real start command runs against a fake docket. Five cases pass:
  - a refusal that clears on retry
  - a refusal that persists
  - an error after docket set the stage, on the first attempt and on the second
  - a read-back that finds a different stage
- The existing half-written recovery tests pass, and all 24 focused tests pass.
- The stage-log model finds no rule breaks, and all 9 mutants are caught.
- Gates at fb10faa: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons, all pass.

Why docket refused that one time is still unknown. The next refusal will show docket's own error.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage logging

At most one 2-second retry, inside the existing loop lock.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
