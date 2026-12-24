## Summary

A fix round sent back now logs the same stage whether it comes before or after your Approve: `review → correct`.

```diff
 launch.py FACTORY_STEPS
-  ('round', 'merge-approval'): ('review', 'build')
+  ('round', 'merge-approval'): ('review', 'correct')   # like ('round', 'integrate') and ('round', 'publish')
 FactoryStageLog.tla  Round
-  merge-approval / approved send-back -> building
+  every send-back point -> fixing
```

No factory edge changes, because `review → correct` is already allowed.

Tickets: sk-xr6.12

## Evidence

- **Before:** `test_fix_round_at_merge_approval_logs_review_correct` failed, logging `merge-approval → review`, then `review → build`.
  **After:** it passes. Every step is `allowed`, and docket's stage is `correct`.
- `verify-factory-stage-log/check.py` reports only the known findings and exits 0. It removed two lines this change explains, both from the old send-back that set the build back to `building`. `mutants.py`: all rules caught.
- `scripts/check.py`: 0 errors. Dispatch suite: 699 tests OK under the current Python and 3.9.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage log

One stage-log row changes. sk-xr6.10, which is open, edits the same verify-skill files and will merge this when it lands.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
