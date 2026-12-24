## Summary

The worktree sweep's `--move` can now migrate old sibling worktrees that build records still name, into `<repo>-worktrees`, and it rewrites every stored path so those builds can still be resumed, restarted and retired. Until now the one-time move skipped them (21 in skills, 74 in docket on 2026-12-20).

```diff
 worktree_sweep.py --move  (recorded, idle sibling)
-  kept: named by an open loop record
+  would move <old> -> <repo>-worktrees/<name>; would rewrite: loop.md, current brief, Pi sessions
 worktree_sweep.py --apply --move
+  under the loop lock: git worktree move, rewrite brief + Pi session headers, then loop.md
+    (Worktree: <new>, Moved from: <old>); undo in reverse on error
+  keep: live terminal in or under it | record in a checkout not supplied | stored Agy conversation
 launch.py restart/resume, closeout.py retire
+  accept a finished Herdr row whose cwd is exactly a recorded "Moved from" path
```

Tickets: sk-xr6.30

## Evidence

- **Before:** a recorded, idle fixture worktree printed `kept …: named by an open loop record`; after a hand move, retire refused with `cannot verify ownership of t1` and restart could not find the Pi session.
- **After:** real-Git fixtures move a recorded build, then the real `launch.py` finds its moved Pi session and restarts it beside a finished earlier attempt at the old path, and the real `closeout.py retire` refuses a live row at the old path but retires once it has finished. 13 sweep CLI tests pass.
- **This machine (dry run only):** `worktree_sweep.py ~/dev/utils/skills --move` → `remove=0 move=0 keep=12`; every sibling today has a live terminal or untracked files (sk-xr6.29 addresses the latter). Nothing was applied.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way for the code; a real `--apply --move` is one-way per worktree and is an owner-run step with coordinators idle.

**Blast Radius:** worktree sweep, build restart/resume and retire lookups

A crash midway through one move can leave Git and the records disagreeing for that worktree.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
