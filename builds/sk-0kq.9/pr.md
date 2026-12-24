## Summary

`closeout.py retire` can clean up a build that was prepared but never started. Today it refuses with "missing Terminal in loop.md", so the ticket has to be closed and the worktree and branch removed by hand, as sk-k6c was on 2026-12-19.

```diff
 closeout.py retire
   check_retire
-    no Terminal in loop.md → refuse
+    no Terminal and last stage is prepare → allowed (skips terminal steps)
+    no Terminal after a later stage → refuse, as today
   git preflight (unpublished commits refuse)   unchanged
   --close: close the ticket; --keep --question: keep it with its ask
   remove worktree and branch; log prepare → end by the existing abandon route
```

Tickets: sk-0kq.9

## Evidence

- **Before:** the new test failed with `refused at check_retire x-1: missing Terminal in loop.md`, exit 2.
- **After:** five CLI tests pass, using real scratch git repos and fake hc and docket:
  - `--close` closes the ticket and removes the worktree and branch
  - `--keep` keeps the ticket with its ask
  - a started build with no terminal still refuses
  - an empty Terminal field at prepare is allowed
  - an unpublished branch commit refuses, with nothing removed
- The stage-log model checks the prepare → end route and finds nothing wrong. All 9 mutants are caught.
- Gates at 76abc05: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons all pass.

No Try it: it applies the next time a prepared build is dropped.

## Merge Danger

**Door:** two-way

**Blast Radius:** retire

Only prepared-only builds take the new path, and the git preflight still runs first.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
