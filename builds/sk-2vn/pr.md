## Summary

One records-only PR no longer stops the whole merge queue. `queue` and `hand-over` skip it with one line naming its own merge path, and they keep going through the other candidates.

```diff
 closeout.py queue [--gate] / hand-over
   for each candidate PR
-    records_only verdict → refused "owner must press Approve"; the whole queue stops
+    records_only verdict → "skip <url>: records only; merge with closeout.py approved --pull <url>"
+                           left out of the trial merge; no handover record
     owner approved       → pinned merge command, as before
```

Tickets: sk-2vn

## Evidence

- **Before:** both new CLI tests exited 2, with "owner must press Approve" for the records-only PR.
- **After:** those tests pass, along with `test_queue_rechecks_approval_after_gates` and `test_approved_records_only`. The owner-approved PR keeps its pinned command, and a skip writes no handover.
- **Gates:** all five pass, run against main 8009d69 (sk-czw merged):
  - `verify-merge-approval` check
  - `verify-merge-approval` mutants
  - `scripts/check.py`
  - the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** merge queue

A records-only PR is never given a merge command by the queue; it still merges through `approved --pull`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
