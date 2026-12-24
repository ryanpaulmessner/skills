## Summary

Tracked records in this public repo stop showing the owner's home path, and the skills check keeps it out.

```diff
 builds/ tickets/ docs/ notes/ research/   (227 tracked files, 937 lines)
-  <home prefix>/dev/utils/…
+  ~/dev/utils/…
 scripts/check.py
+  FAIL home path in <file>: write it as ~      # tracked files under those folders, Path.home() at run time
 skills/dispatch/closeout.md
+  other repos can run the same one-time rewrite and add a similar check
```

Tickets: sk-3du

## Evidence

- **Before:** `git grep -c "$HOME" -- builds tickets docs notes research | wc -l` → 227.
  **After:** 0.
- Every rewritten file equals its old content with only the prefix replaced, using the same rule as dispatch's `scrub`: 0 mismatches, and no file outside the five folders changed.
- `test_home_path_in_tracked_record_fails_gate` failed before the check was written, and passes now. `test_tilde_home_in_tracked_record_passes_gate` passes. The tests use a fake `HOME`.
- `python3 scripts/check.py`: 0 errors.

No Try it: records and a check only.

## Merge Danger

**Door:** two-way

**Blast Radius:** skills gate

Git history keeps the old path. Rewriting history is the owner's call and isn't part of this. A later commit that adds the path fails the check, and `publish` and `records` already rewrite it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
