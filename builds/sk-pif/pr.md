## Summary

Publishing a build that changes what a user sees takes one run. Before, the body's `Captured: <base> <head>` line had to name a commit that publish itself then replaced, so every design pull request was refused at push after the gates had run, and needed a second full run.

```diff
 closeout.py publish, design build
   Captured: <base tip> <build tip before publish>     checked first, as before
   merge the base, commit the report
-  push: Captured must name the new tip               →  always refused once
+  compare the captured tip with the new tip, ignoring builds/
+    same product code        →  go on to gates and push
+    anything else differs    →  stop before the gates; print the exact Captured line to recapture for
   a retry after a failed gate, push or gh call is accepted only at the exact tip publish left
```

The guarantee is unchanged: the screenshots were taken from the product code being published. If merging the base brings in other code, publish still asks for a recapture; it now says so before the gates, not after.

closeout.md step 5 changes one sentence to match.

## Evidence

- **Before:** the docket coordinator hit the second run on all seven design pull requests on 2026-12-15. Three new tests on scratch git repos failed first: the one-run case passed its gates then failed at push; a product-changing merge reached the gates when it should have asked for a recapture; a retry after a failed gate rejected the original line.
  **After:** all pass. The one-run test checks both merge parents, the report on the remote and the exact posted body; the product-change test checks nothing was pushed, the refusal repeats on retry, and publish succeeds once the line is corrected.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK (rerun at publish) and 264 tests OK under Python 3.9 (build's run); `scripts/check.py` 0 errors.

**Not verified:** a real design publish against GitHub; the docket coordinator's next design pull request will be the first.

## Merge Danger

**Door:** two-way

**Blast Radius:** publish

The Captured line is the proof that screenshots match the code. The only difference now accepted between the captured commit and the published one is content under `builds/`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
