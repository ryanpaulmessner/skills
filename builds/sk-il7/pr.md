## Summary

A design round whose mockups were built on an unmerged branch that origin has can now be retired. Before, retire refused it ("unsafe design round base") and no flag got past the refusal; two real docket rounds are stuck on it.

```diff
 closeout.py retire <ticket> --design-round
   recorded base must be an ancestor of the prototype tip            (unchanged)
-  recorded base must be in the main checkout's HEAD
+  git fetch --prune origin, then:
+  recorded base must be in the default branch or on some origin branch
+    (other than the prototype's own)                 → else refused
+  every commit that would be lost must be the round's own work:
+    a merge made in the round is fine, but each branch merged in
+    must itself be on origin                         → else refused, naming up to three commits
+  fetch fails                                        → refused
   --discard-design-branch still only skips the image proof; it does not override these

 launch.md, Design round
+  if the mockups must show unmerged work, start from a branch on origin and name it in the brief
```

## Evidence

- **Before:** a test with the real case's exact shape (worktree from an unmerged origin branch, a second origin branch merged in locally, prototype commits, images pinned) → exit 2, `unsafe design round base`.
  **After:** it retires without the abandon flag; worktree and local branch are gone.
- The old code was also too loose in two ways the new tests caught: it exited 0 when the prototype had merged in a branch that existed only locally (that work would have been deleted), and when the origin fetch was broken. Both now refuse before anything is removed.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 228 tests OK (rerun by the coordinator); the round tests use real git worktrees and a bare origin. `python3 scripts/check.py` → 0 errors.

**Not verified:** the real retire. After merge the docket coordinator reruns `closeout.py retire docket-u7y --design-round`; that is the acceptance for the ticket.

## Merge Danger

**Door:** two-way

**Blast Radius:** design rounds

Retire now runs `git fetch --prune origin` in the main checkout, which drops local tracking refs for branches deleted on origin. A branch pushed by someone else after the check and before the delete is outside what the check can see.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
