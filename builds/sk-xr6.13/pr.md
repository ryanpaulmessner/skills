## Summary

Build records now show holds, recoveries and model fallbacks, each with its cause, and review gets its own start time. This closes phase 1's gaps 1 and 2 before the runner starts watching.

```diff
 loop_record.py event
+  hold      --cause <decision-22 cause> --state <s> --fact <f> [--recovery <addr>]
+  recovery  --outcome resume|owner|abandon [--resume-at <state>] --reason --evidence
 launch.py
+  review-start <ticket>              # logs build|correct → review at entry; safe to repeat
+  round --sent-back --from <file>    # review → build; plain round still review → correct
   restart / resume / fallback / hold-limit → write their own recovery, fallback or hold events
 closeout.py retire --keep --waits-on
+  logs a hold, cause owner, fact naming the dependency
```

Tickets: sk-xr6.13

## Evidence

- **Before:** the CLI rejected positional holds, and `review-start` and `--sent-back` didn't exist.
- **After:** 57 focused tests pass. In a scratch fixture, review was logged 2 seconds before publish ran, and close-out didn't rewrite it.
- Old rows still parse: 398 rows across 52 existing stage logs. Events don't change the stage, and docket's stage is unchanged.
- The stage-log model has no invariant breaks, and all 11 mutants are caught, including removing review entry and the sent-back move.
- Gates at 87badd1: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

Not shown here: acceptance 14 is judged over the next 5 real builds. No Try it: coordinators start running `review-start` after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage log

Every build writes these rows. They're additive JSON rows, and older readers skip unknown kinds.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
