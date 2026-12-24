## Summary

The coordinator can bring an open PR up to date with its base in one command. Your Approve then carries across that clean merge, using docket's `approval_carried` (docket #420) and dotfiles' guard change (dot-i65). `closeout.py approved` also explains a `blocked` answer (docket #422) by listing what blocks it.

```diff
 closeout.py
+  tip-merge <ticket> | --pull <url>
+    detached trial: git merge --no-ff --no-edit <base tip> → run the recorded gates at that SHA
+    pass → recheck PR, base and origin → fast-forward the branch → push (no force)
+    conflict | gate fails → branch tips unchanged; launch.py round with git output or the gate log
+    only behind, or merge state unclear → refuse
   approved
+    approval_carried: approved_head must be 40 hex → print the merge pinned to the current head
+    blocked → list each blocker; no merge command
```

Tickets: sk-czw

## Evidence

- **Before:** the carry and blocker tests failed on the old approval path, and the only-behind test failed against the stub.
- **After:** nine focused tests pass. The tip-merge tests use a real local bare remote and the real `launch.py round`. They check:
  - the pushed commit's two parents and tree
  - that the gates ran on that exact SHA
  - that a conflict, a failed gate or a moving base leaves both tips unchanged
- **verify-merge-approval:** no rule breaks, and all 24 mutants are caught, including a carried verdict without a valid source SHA or at another head. The model of docket's pull answers was reconciled through #422 and pinned at a06b132.
- Gates at 79090ef: the verifier check and mutants, `scripts/check.py`, and the dispatch suite on both Pythons all pass, with the installed dot-i65 guard.

No live GitHub write was made from the build. No Try it here: the first real tip-merge is the Try it.

## Merge Danger

**Door:** two-way

**Blast Radius:** merges

`approved` prints every merge command. tip-merge pushes to a PR branch only after a clean trial merge and passing gates.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
