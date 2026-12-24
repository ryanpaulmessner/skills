## Summary

A build in a prototyping project now goes from `build` straight to `publish`, skipping the review stage, when it changes nothing a user sees. The skip is an edge on the factory graph with a guard, not a branch hidden in a procedure.

```diff
 publish (build at stage build, gates pass)
+  if the build is non-visible
+     and `docket repo review-routing --json` returns needs_review: false   # literal false only
+    log build -> publish            # no review verdict written
+  else
     log build -> review -> publish  # unchanged: true, null, lookup error, visible builds
```

- The skip writes the same head-bound gate check as before, which is the evidence docket's reader already accepts on `build -> publish` (docket-p9m.21, merged). Docket still decides whether the merge is allowed.
- Fix rounds at `correct` still go through review. Visible builds keep review and Try it. Mockup rounds still cannot publish.
- `factory.yaml` gains the guarded edge and a matching runner row; the stage-log model gains the edge and a mutant that removes it.

## Evidence

Nothing to try by hand here: the live check is a form-engine prototyping build merging with a notice, which is yours after merge (form-engine is parked).

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_prototyping_publish_skips_review_with_gate_evidence_at_pushed_head` failed: the CLI logged `build -> review -> publish`.

  **After:** the `-k prototyping` run passes 5 tests with real git: the direct edge, fallback to review for `true`, `null`, a lookup error and numeric `0`, a fix round, a visible build, and a carried gate pass naming the pushed head.

- Stage-log model: no rule breaks in 616 NoFaults and 2,698 OneFault states; all mutants caught, including the one that removes `build -> publish`.

Not verified: a live typed merge through docket and GitHub.

Known and ticketed separately (sk-xr6.49): the model's Restart guard predates a merged change to `launch.py restart`. This PR leaves the model's sync marker alone.

## Merge Danger

**Door:** two-way

**Blast Radius:** reviews

A wrong guard would let a build that needs review publish without one. Only a literal `false` from docket's routing takes the edge, and production and personal projects return `true`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
