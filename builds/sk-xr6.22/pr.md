## Summary

A gate receipt written by publish before sk-mar (PR 241) records `tested` but no `documents`. Today, `approved` and `regate` refuse it with a generic "invalid gates or changed head", and even `regate --gate` can't replace it. This is what happened on foreman fm-0v5.1. Current publish already writes `documents` after a no-op base merge, so the writer stays as it is.

```diff
 approved / regate, ticketed, reading gates.json
   tested == tip                                   → as before
   tested != tip, documents recorded               → as before: tree may differ only at those paths
-  tested != tip, no documents                     → "invalid gates or changed head"
+  tested != tip, no documents                     → refuse, naming: closeout.py regate <ticket> --gate '<command>' …
 regate --gate on that legacy receipt
-  refused
+  checks the PR's current head, reruns the given gates on a trial tree, replaces the receipt
```

Rebuilding the document paths from the old receipt would trust an inferred allowlist in place of the recorded one, so the legacy format gets an exact recovery command instead.

Tickets: sk-xr6.22

## Evidence

- **Before:** `test_legacy_reused_receipt_requires_explicit_regate` reproduced the generic refusal from both commands. `regate --gate` exited 2.
- **After:**
  - Five CLI tests pass, using real git with a fake docket and GitHub:
    - legacy recovery
    - the no-op publish and pinned merge
    - rerunning gates when the base moves
    - refusing a tree that differs outside the recorded paths
    - refusing a changed head
  - `verify-merge-approval`'s `ExactGates` now requires `documents` whenever `tested` differs from the tip, and its new mutant is caught.
- **Gates:**
  - `scripts/check.py`, the verify-merge-approval check, and the dispatch suite on both Pythons all pass.
  - `mutants.py` passes on the merged head, after sk-czw (PR 247) updated its three anchors for the installed merge hook.

## Merge Danger

**Door:** two-way

**Blast Radius:** merge approval

Stricter only for a receipt format no current publish writes; recovery is one regate.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
