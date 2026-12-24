## Summary

A fix round sent after publish's gates pass but before the PR is posted now shows in the stage log as `publish → review → correct`. Before, the log stayed at publish while the builder was fixing.

```diff
 factory.yaml
   publish:
-    to: merge-approval
+    to:
+      - stage: merge-approval  (pull request posted)
+      - stage: review          (review findings arrive before the pull request is posted)
 launch.py FACTORY_STEPS
+  ('round', 'publish') -> review, correct
```

`verify-factory-stage-log` changes as well:
- Finding B's four lines are removed (GONE).
- The model's `Round` guard no longer treats a build that's publishing (gates passed, no PR yet) as already published, so it matches the code.
- One more Finding C line is added to the known findings, with a comment naming sk-xr6.10: a failed write during a visible publish leaves try-it, and a round there logs try-it → build.

Tickets: sk-xr6.9

## Evidence

- **Before:** `test_fix_round_after_publish_gates_logs_review_correct` failed, because the round logged `build → review`, then `review → publish`.
  **After:** it passes.
- `verify-factory-stage-log/check.py` after merging main (sk-xr6.8): exit 0, `check: only the known findings`. `mutants.py`: 0 missed.
- `python3 scripts/check.py`: 0 errors. Dispatch suite: 678 tests OK under the current Python and 3.9.

Not run: `replay.py` on the new path. The unit test covers the code path.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory

One edge added to the factory graph, and one stage-log row. The added C line stays in the known findings until sk-xr6.10 fixes it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
