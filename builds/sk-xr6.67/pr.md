## Summary

`closeout.py retire --keep '<reason>' --abandon` now cleans up a build whose pull request was closed without merging, or never opened, once the owner has dropped it. It refused before with `need a MERGED pull request for <branch> into <base>`, so on 2026-12-21 the docket coordinator removed a worktree by hand and the local branch was left behind (docket-xg4.37.2, pull request 479).

```diff
 closeout.py retire --abandon   (build with commits)
-  needs a MERGED pull request
+  pull request OPEN                  -> refuse: close it before abandoning
+  any local commit not on origin     -> refuse, list the commits, remove nothing
+  CLOSED unmerged, or none, all on origin -> remove the worktree, delete the local branch
+                                         remote branch, asks and holds untouched
```

- "On origin" is checked against the branches origin advertises now (`git ls-remote --heads origin`), not local tracking refs, which can be stale.
- The branch tip is checked again before the worktree goes, and only that exact tip is deleted.
- Merged retire, unchanged builds and design rounds are unchanged; the existing abandon tests are unchanged and pass.
- `closeout.md` and `recovery.md` describe the new refusals.

## Evidence

Nothing to try by hand without a dropped build.

- **Before:** `python3 -m unittest test_closeout.FactoryStageTest.test_retire_keep_abandon_removes_a_published_branch_with_a_closed_pull` (in `skills/dispatch/scripts`) refused with `need a MERGED pull request for feat/demo into main`.

  **After:** it passes, and `-k abandon` runs 14 tests with real Git worktrees, bare origins and a fake `gh`. They cover a closed pull request, none at all, an open one listed beside a newer closed one, unpublished commits, a stale tracking ref, and a separate code repo.

- Two mutations each turn a test red: treating every commit as published, and checking only the first pull request for `OPEN`.

Not verified: a real abandoned build on GitHub.

## Merge Danger

**Door:** one-way for the branch it deletes

**Blast Radius:** coordinators

It deletes a local branch, and only after proving every commit on it is on origin; the remote branch stays, so the work is recoverable from origin.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
