## Summary

A build that ran its test sessions from a subfolder is no longer refused at publish, at another round or at retire over the harness log those sessions leave in a nested `.pi/` folder.

```diff
 dirty-worktree check (one definition in launch.py, used by publish, round and retire)
-  allowed: untracked files under .pi/ at the worktree root
+  allowed: untracked files under a directory named .pi at any depth, when
+    every folder on the way to it is a real directory (no symlink), and
+    git tracks nothing inside that .pi
   everything else untracked, and any tracked change: refused, naming the file
   retire: deletes exactly the .pi folders the check accepted, then removes the worktree
```

Chosen over telling builds to tidy up in the brief: a rule in code cannot be forgotten, and the same folder at the root was already allowed.

## Evidence

- **Before:** `closeout.py publish sk-206` refused: `dirty worktree: ?? skills/dispatch/.pi/jev-lens.log`; five new tests on scratch git repos failed the same way for publish, round and retire.
  **After:** all five pass. Publish leaves the logs in place and does not publish them; a symlinked `.pi`, a `.pi` with a tracked file in it, and an ordinary untracked file are each still refused by name.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK (rerun at publish) and 245 tests OK under Python 3.9 (build's run); `scripts/check.py` 0 errors.

## Merge Danger

**Door:** two-way

**Blast Radius:** close-out

A real untracked file placed under a folder named `.pi` would no longer stop a publish, and retire would delete it with the worktree.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
