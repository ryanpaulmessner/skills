## Summary

`closeout.py` gives every merge commit it makes a conventional subject, so repos whose `commit-msg` hook enforces conventional commits (dotfiles runs `cog verify`) accept them. A merge a hook refuses is now reported as that, instead of sending the build a fix round for a tree that passes its gates.

```diff
 tip-merge, regate
-  git merge --no-ff --no-edit <base>     → "Merge commit '<sha>' into HEAD"
+  git merge --no-ff -m "chore(<ticket>): merge <base> into <branch>"
 queue --gate trial merge
+  -m "chore(<ticket>): trial merge <head short> into <base>"
 tip-merge failure
+  no unmerged paths → "merge commit refused by a hook; nothing was pushed" + Git's output, no fix round
   conflict or failing gate → fix round, as before
```

Tickets: sk-xr6.75

## Evidence

- **Before:** on 2026-12-22, dotfiles PR 154 (dot-1d0): `tip-merge` failed with `git merge failed` and sent a fix round; the hook said `Missing commit type separator :`. In a fixture with a strict `commit-msg` hook, `tip-merge`, `regate` and `queue --gate` all failed the same way.
- **After:** with the strict hook all three succeed with the subjects above; with a hook that refuses everything, `tip-merge` reports the refusal, sends no round and changes no ref or gate receipt; conflicts and failing gates still send a round. A tip-merged head republishes without a new review.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** `tip-merge`, `regate`, `queue --gate`

Another kind of non-conflict merge failure in `tip-merge` is also labelled a hook refusal; Git's own output is shown with it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
