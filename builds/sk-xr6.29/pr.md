## Summary

The worktree sweep no longer keeps an old build worktree forever just because it holds known throwaway files. You chose the list (question sk-q-8615b0f093b9a0e6): Python bytecode caches, a Pi session folder at the worktree root, and docket's Cargo `target/`. Any other untracked file still keeps the worktree, and the dry run now shows what each kept worktree holds.

```diff
 worktree_sweep.py  untracked-files guard
-  any untracked or ignored entry → keep
+  every entry matches DISPOSABLE → guard passes; the other keep rules still apply
+    **/__pycache__/**/*.pyc   regular files under real directories
+    .pi/**  (root only)       real directory, nothing in it tracked
+    target/** (root only)     ignored, untracked, beside Cargo.toml, origin is the docket GitHub repo
+  anything else, symlinks, embedded repos, nested .pi/ → keep
 dry run
+  under each keep: entries grouped by pattern with counts
 --apply removal
+  unlink only the listed unignored files (no symlink follow), then non-forced git worktree remove
```

Tickets: sk-xr6.29

## Evidence

- **Dry runs on this machine, no `--apply`:**

  | Checkout | Would remove | Kept | Kept for untracked files |
  |---|---:|---:|---:|
  | skills | 0 → 0 | 12 → 11 | 6 → 0 |
  | docket | 5 → 10 | 105 → 103 | 70 → 9 |
  | dotfiles | 3 → 19 | 19 → 4 | 16 → 0 |

  Most of the rest stay for open build records (55) or unpublished commits (8).
- **Tests:** 12 real-Git sweep tests: each throwaway kind alone is removed; mixed files, a symlinked or tracked or nested `.pi/`, unexpected cache files, `target/` without `Cargo.toml` or not ignored, and embedded repositories are kept; a move carries every file.
- One existing `test_closeout.py` assertion changed: its fixture is now kept for its open build record instead of its `.pi/` folder.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way for the code; each real `--apply` removal is one-way.

**Blast Radius:** worktree sweep `--apply`

A removed worktree's `.pi/` folder (its Pi session and any design evidence) goes with it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
