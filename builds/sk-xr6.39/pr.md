## Summary

After a failed merge, the runner runs `closeout.py regate` once and uses its result to choose row 29 or row 30. Neither row runs regate again as an effect. This is how foreman already behaves.

```diff
 factory/factory.yaml   x-runner rows 29–30: merging --merge_failed (runner)-->
+  # 29-30: run closeout.py regate once per merge_failed event, before choosing a row.
   29  guard: clear, regate_passes  # uses the shared closeout.py regate result  → merging
-      effects: regate, approved
+      effects: approved
   30  guard: clear, regate_fails   # uses the shared closeout.py regate result  → reviewing
       effects: log_review, start_reviewer   (unchanged)
 docs/specs/factory-runner.md   decision 20 and rows 29–30 say the same
```

Before, both guards needed regate's result, yet row 29 listed regate as an effect to run after its guard, and row 30 never ran it. Foreman's coordinator found this in fm-0v5.7. `check_factory` checks only the shape of effect lists, not their names, so it doesn't change.

Tickets: sk-xr6.39

## Evidence

- **Gates:** all four pass at 49d2b17:
  - `scripts/check.py`
  - the scripts tests, including `check_factory` on the real factory
  - the stage-log check and its mutants

  Only rows 29 and 30 and their comments change.
- **No test:** there's no new test, because no check covers effect names. The change is wording plus one effect removed.

## Merge Danger

**Door:** two-way

**Blast Radius:** factory blueprint

Foreman takes the change at its next pin bump, and it already runs regate once.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
