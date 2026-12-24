## Summary

If a merge fails after your Approve and the build is published again or sent back, the stage log now follows it out of integrate instead of staying there.

```diff
 factory.yaml
   integrate:
-    to: close-out
+    to:
+      - stage: close-out   (merge verified)
+      - stage: review      (the merge fails or the PR is sent back after approval; a new head needs review and a fresh Approve)
 launch.py FACTORY_STEPS
+  ('publish', 'integrate')          -> review, publish, merge-approval
+  ('publish visible', 'integrate')  -> same
+  ('round', 'integrate')            -> review, correct
```

That one new edge mirrors the existing merge-approval → review edge for a changed head.

`verify-factory-stage-log` changes as well:
- Finding A's 8 lines are removed (GONE).
- The model's hand-written `Round` effect gains one conjunct: a round after approval goes to fixing.
- **The check's exit code changes.** It exits 0 when every finding is KNOWN and none is GONE, and 1 on any NEW or GONE line or a TLC error. Before, it exited 1 whenever any finding remained, so it couldn't be a gate. SKILL.md says this.

Tickets: sk-xr6.8

## Evidence

- **Before:** after `approved`, a republish or a send-back round logged nothing, so the log stayed at integrate. The two new tests failed.
  **After:**
  - `test_republish_after_approval_logs_integrate_back_through_review` and `test_sent_back_round_after_approval_logs_out_of_integrate_to_correct` pass, with every entry `graph: allowed`.
- `verify-factory-stage-log/check.py`: exit 0, 42 KNOWN, 0 NEW, 0 GONE.
  - Exit contract: an extra known line (GONE) exits 1, and a removed known line (NEW) exits 1.
  - `mutants.py`: 8 caught, 0 missed.
- `python3 scripts/check.py`: 0 errors. Dispatch suite: 679 tests OK under the current Python and 3.9.

Follow-up filed as sk-xr6.12: a send-back before approval still logs review → build, not review → correct.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory

One edge added to the factory graph, and three stage-log rows. The verify check becomes usable as a gate.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
