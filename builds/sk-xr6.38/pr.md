## Summary

When a build publishes, its loop record now notes which PR, head, target branch and base commit it was published against. Docket's collision report (docket-p9m.19.7) uses that to join each launch to its PR.

```diff
 loop stage row  publish → merge-approval
   at, evidence "URL at SHA"                     (unchanged)
+  pull_pin: {pull, head, target, base}          optional; docket's field names
+    pull, head   = the row's evidence
+    target, base = the base branch and the final base SHA checked before push
 launch.py factory_step
+  carries pull_pin through the existing lock, retries and the printed recovery command
 loop_record.py stage
+  refuses a pin whose pull or head disagrees with the evidence, before writing
```

Rows written before this change stay valid, and docket reads their target and base as unknown. Docket, the pull records and the stage transitions don't change.

Tickets: sk-xr6.38

## Evidence

- **Before:** `test_publish_pins_the_pull_and_its_target_base_on_the_merge_approval_row` failed with `0 != 1`: no row had a pin.
- **After:** it passes. Other CLI tests (real git, fake gh and docket) cover:
  - a target other than main
  - a base that moved during publish
  - a failure after the push, which writes no pin
  - manual recovery after both remote refs moved, which keeps the original pin
  - a retry while an earlier stage is still queued
  - old rows parsing and tallying
  - a mismatched pin refused without a write
- **Stage-log model:** it doesn't model row contents, and it passes unchanged (608 states with no fault, 2,666 with one fault). All 14 mutants are caught.
- **Gates:** all five pass at fa044b9:
  - `scripts/check.py`
  - the stage-log check and its mutants
  - the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** loop record

This adds one optional field to one row.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
