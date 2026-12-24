## Summary

The stage recorder refuses to log `end` for a build whose log already ends at `end`. Five docket builds carry an extra off-graph `start → end` row in the same second as their `close-out → end`. A separate `loop_record.py stage --to end` run after `closeout.py retire` wrote it, and the recorder read that as a new build starting. Retire itself already logs one end row, and it doesn't change.

```diff
 loop_record.py record_stage (under the loop lock)
+  to == end and the persisted log already ends at end → refuse (exit 2), write nothing
   a new build after end still starts from start
```

Tickets: sk-xr6.17

## Evidence

- **Before:** a work-branch CLI regression reproduced `[close-out → end, start → end (off-graph)]` after retire plus the separate end command.
- **After:**
  - the second command exits 2, `loop.md` is byte-for-byte unchanged, and `tally` reports 0 off-graph steps
  - a later build still starts at `start`
  - a log that's missing its end row still gets exactly one
- Stage-log model: no rule breaks, and all 9 mutants are caught.
- Gates at 6cfc967: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

Existing rows stay as written. Docket's coordinator has dropped the manual end step. No Try it: the recorder now refuses a repeated end.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage log

Only a repeated end is refused.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
