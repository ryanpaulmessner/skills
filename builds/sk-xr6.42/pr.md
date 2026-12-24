## Summary

`closeout.py approved --pull <url>` now records the approval when the URL is a recorded build's pull request. Before, only `approved <ticket>` wrote the `merge-approval -> integrate` stage row and the typed-verdict receipt; the URL form printed the pinned merge and recorded nothing, so retire wrote a row with no head and foreman's watcher disagreed.

```diff
 approved --pull URL
+  look up the PR's head branch among builds/*/loop.md
+  if a build matches
+    require URL == that build's PR        # never substitute another PR
+    check its gates at the pinned head
+    log merge-approval -> integrate with "URL at head"
+    save any typed verdict for retire
+  else
     check docket's approval and print the pinned merge   # unchanged: records-only pulls
```

Both forms now take one path for a recorded build. `require_approval`, the merge guard and the receipt format are unchanged. `closeout.md` step 6 says which form does what.

## Evidence

Nothing to try by hand: covered by CLI tests with real git and fake `gh` and docket.

- **Before:** `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.FactoryStageTest.test_approved_pull_logs_the_pinned_integrate_row`

  ```text
  ('publish', 'merge-approval', 'allowed') != ('merge-approval', 'integrate', 'allowed')
  ```

  **After:** five focused cases pass (`Ran 5 tests ... OK`): the pinned row with exact evidence and no duplicate across forms, the typed receipt, refusal to substitute a different PR for the branch, missing-gates refusal in both forms, and unchanged behaviour for a pull with no build record.

- The merge-approval check and mutants and the stage-log check and mutants all exit 0, with both full suites on both Pythons, at 8bc2124.

Not verified: a live GitHub pull request; the tests stub the forge.

## Merge Danger

**Door:** two-way

**Blast Radius:** merges

This is the step that prints the merge command. A fault here could refuse a legitimate merge or record an approval row wrongly; it cannot merge anything itself, and docket's approval and the merge guard still decide.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
