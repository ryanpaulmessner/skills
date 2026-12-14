## Summary

The weekly intervention report runs only when the owner says yes during weekly skills upkeep, and writes where he says. No schedule.

```diff
 skills-sync
+  Weekly upkeep only. Before step 1, ask once: "Run the weekly intervention report
+  on your session transcripts? If yes, where should I save it?"
 analyze-sessions, weekly intervention report
-  Write the report to notes/interventions/<date>.md in the current workspace
+  Use the destination from Ryan's weekly upkeep answer ... send Ryan the path. Do not apply any fix.
```

A no, silence or a missing destination skips transcript and cache access; the sync continues either way.

## Evidence

- **Before:** the workflow ran once in October and nothing offered it; its default path pointed at a workspace that is gone.
  **After:** the offer sits before the sync's early exit, so it is reached even with zero sync candidates; quoted lines are in the build report.
- `git ls-files '*timer*' '*weekly*'` is empty before and after: nothing scheduled. `python3 scripts/check.py`: 0 errors.

**Not verified:** the report was not run (it reads private transcripts), and no fresh-agent run of the new wording was done.

## Merge Danger

**Door:** two-way

**Blast Radius:** upkeep

🤖 Generated with [Claude Code](https://claude.com/claude-code)
