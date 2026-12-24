## Summary

`closeout.py publish` now absorbs up to three moves of the base branch in one run instead of one. Each time main moves while it gates, it merges the new tip, reruns every gate on the result and tries the push again. On 2026-12-21 three publishes failed with `base moved; sync and recapture` after main moved twice during their gates, and each rerun cost a full gate cycle of about 35 minutes.

```diff
 closeout.py publish
-  base moved once  -> merge, gate again, push
-  base moved again -> "base moved; sync and recapture"
+  base moved       -> merge the new tip, gate again, push   (up to --max-base-moves, default 3)
+  limit reached    -> "base moved; sync and recapture (base-move limit reached (3); base moves absorbed: 3)"
+                      Rerun: <the exact publish command>
```

- The pushed head is always the one the gates last passed on, and `gates.json` names it.
- These still stop at the first move: a merge conflict, a changed base branch, and a pull request body with captured screenshots or recordings (they show the old base).
- `approved`, the merge guard and docket are unchanged.

## Evidence

Nothing to try by hand: it shows only when main moves during a publish.

- **Before:** `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_publish_opens_a_pull_after_two_base_moves` exited 1 at the second push with `base moved; sync and recapture`.

  **After:** it passes. The fake remote moves main twice during one publish; the test checks both merge parents, the three gated heads, the pushed head's receipt and a single pull request.

- With `--max-base-moves 1`, publish stops after one move without pushing or opening a pull request, and prints the rerun command. Changing the limit comparison from `>=` to `>` makes that test fail.
- The coordinator merged main again (adding PR 309's lock wait) and resolved one conflict in `main()`; 12 focused tests from both sides pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator's publish runs this path. A publish can now take up to three extra gate cycles when main is busy instead of stopping after one.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
