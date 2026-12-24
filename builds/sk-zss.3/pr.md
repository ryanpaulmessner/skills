## Summary

The stage log records each gate run and each review verdict as a `check` entry bound to the exact head it judged. Merge types (sk-zss.2) and docket can then see which commit passed which check. A check never moves the stage.

```diff
 loop.md stage log
+- Stage: {"kind":"check","check":"gate"|"review","head":<40 hex>,
+          "result": gate "pass"|"fail" / review "pass"|"findings"|"sent-back",
+          "stage","foreman","evidence", optional "tested" (gate only, when it differs from head)}
 closeout.py
+  gate, publish (run, rerun, carried pass), regate → gate check
+    regate names the trial-merge SHA; a carried pass names the published head (+ tested if different)
+    a tree-changing base merge reruns gates instead of carrying
 launch.py
+  review → publish or try-it  → review "pass"
+  round (findings / --sent-back) → review "findings" / "sent-back"
+  a later base move doesn't inherit the review verdict
```

Tickets: sk-zss.3

## Evidence

- **Before:**
  - a standalone gate wrote no check
  - publish logged the gate but not the review verdict
  - `round --sent-back` logged no verdict
  - a stage retry dropped the planned verdict
- **After:** focused CLI tests pass for all four. They also cover:
  - a carried pass on an unchanged tree, and a rerun on a changed one
  - refusal with no head
  - regate at the trial head
  - try-it ordering
  - old and mixed logs give the same tally and current stage
  - half-written recovery keeps exactly one check
- The stage-log model's mutants catch all 11.
- Gates at dff8449 (main merged at 02bea9a): `scripts/check.py`, the verify-factory-stage-log check, the verify-merge-approval check, and the dispatch suite on both Pythons, all pass.

Docket's reader, the merge-approval rules and `HEAD_MOVES` are unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage logs

Entries are additive. Old logs parse and tally as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
