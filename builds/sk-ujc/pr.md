## Summary

When another PR merges while `closeout.py publish` is running its gates, publish now merges the new base and reruns the gates once, instead of stopping with "base moved; sync and recapture".

```diff
 publish
   merge base, gates, push
-    push: base moved → stop "base moved; sync and recapture"
+    push: only the base tip moved, first time, no design captures
+      merge_moved_base       # merge the new tip; on failure abort and stop as today
+      gates                  # full rerun at the merged head; gates.json names it
+      push                   # a second move stops as today
```

Builds with design captures still stop, because their `Captured:` line names the old base. `records` is unchanged.

Tickets: sk-ujc

## Evidence

- **Before:** a base that moves during the gates ends publish with `failed at push …: base moved; sync and recapture`, and the coordinator reruns the whole publish.
  **After:** `test_publish_merges_a_base_moved_during_gates_and_reruns_them_once`: the gates run twice, the pushed head is a merge whose second parent is the moved tip, `gates.json` names the pushed head and the moved base, and one PR is opened.
- The stop cases are tested:
  - a conflicting move stops with git's output, a clean tree and no push
  - a second move during the rerun stops
  - a design build stops after one gate run
  - a reused `closeout.py gate` pass gets a full rerun
- The stage log stays `build→review, review→publish, publish→merge-approval`.
  - `verify-factory-stage-log` reports no rule breaks.
  - `verify-merge-approval` check reports no rule breaks. Its mutants report one miss, which also happens on main: the installed hook's text has drifted. That's filed separately.
- Dispatch suites: 722 tests OK on the current Python, and OK on 3.9.

No Try it: the retry only happens when another PR merges mid-publish. The tests reproduce that.

## Merge Danger

**Door:** two-way

**Blast Radius:** publish

Every publish takes this path. Approve and the merge guard are untouched, and a gate record never names a head that wasn't gated.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
