## Summary

The Stop hook's check for stalled Go tickets and stale holds works again. Since pull request 97 it has failed silently: the hook runs `go-state.py` with `python -I`, which leaves the script's own folder off the import path, so the new sibling import `house_toml` could not be found and the hook only noted "check unavailable".

```diff
 go-state.py, closeout.py, devserve, scripts/check.py
+  put the script's own resolved folder on the import path
   import house_toml

+test_isolated_imports.py
+  runs every script that imports house_toml with `python -I`, through a linked folder
+  (as the hook does), and fails if a new importer is not on its list
```

Written by the coordinator, not a build: eight lines plus the test. Found by the docket coordinator's review.

## Evidence

- **Before:** `python3 -I ~/.claude/skills/dispatch/scripts/go-state.py` → `ModuleNotFoundError: No module named 'house_toml'`. The new test failed for four of the five scripts (`scripts/sync.py` already set its path).
  **After:** the test passes for all five; `python3 -I go-state.py` in the worktree prints the board and exits 4 (empty board).
- `scripts/check.py` 0 errors; `unittest discover` passes in `scripts`, `skills/devserve/scripts` (52 tests) and `skills/dispatch/scripts` (263 tests), the first and last also under Python 3.9.

**Not verified:** the hook itself firing on a stalled ticket; it lives in dotfiles and its coordinator has been told.

## Merge Danger

**Door:** two-way

**Blast Radius:** imports

Once merged, the Stop hook starts blocking again when a Go ticket is stalled or a report is unreported; that is its intended behaviour, off since pull request 97.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
