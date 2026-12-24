## Summary

Publish no longer reuses a build's gate pass across a merge with main that changes the files. PR 233 merged with failing tests that way. The gates rerun unless the merged files exactly match what was tested. A reused pass is accepted only when the pushed files differ from the tested ones solely in the exact paths publish's documents commit wrote.

```diff
 closeout.py publish
   merge(a)
-    keep the receipt when the merge commit's parents are (head, base)
+    keep it only when merged tree == tested tree; otherwise rerun every gate before pushing
   write_documents(a)
+    record the exact paths the documents commit changed (receipt "documents")
 gate_record (approved, merge)
+  a receipt with "tested": tip and tested trees may differ only in "documents"; else refuse
```

Tickets: sk-mar

## Evidence

- **Before:** the clean-merge regression, where the merge breaks a gate, expected exit 1 but got 0 and printed `push feat/demo: ok`. The gates ran once instead of twice.
- **After:** that merge pushes nothing. A changed merge that passes writes a fresh receipt. An unchanged tree reuses the pass. Approval refuses a file beside the allowed documents, and a tree ID passed off as a commit.
- verify-merge-approval check and mutants pass, including a new mutant that drops the path check.
- Gates at 9c97c6a: verify-merge-approval check and mutants, `scripts/check.py`, and the dispatch suite on both Pythons all pass.

Older carried receipts with no path list now need a fresh publish. No Try it: it shows only on the next publish whose base moved.

## Merge Danger

**Door:** two-way

**Blast Radius:** publish and merge

Every publish and approval check reads the receipt. A wrong refusal means a gate rerun or a republish, never a bad merge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
