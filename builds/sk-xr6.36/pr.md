## Summary

A held build that recovers resumes exactly where it stopped, so it can't skip a guarded step such as the design pick. From there, the normal rows move it on from the records at the next read. This is the owner's final rule, fm-q-b0f991ac71a0aa4f, which replaces fm-q-cc56e9defa91ec90.

```diff
 factory/factory.yaml   x-runner row 37: held --recovery_resume (agent)-->
-      guard: return_to_or_edge   # target is return_to or on an edge from its stage
-      to: target
+      guard: return_to_only      # resume_at must match the interrupted state
+      to: return_to
 scripts/check_factory.py
-  accepts a dynamic `target` for recovery under the return_to_or_edge guard
+  refuses any recovery_resume destination other than return_to
 docs/specs/factory-runner.md   row 37, decision 22, acceptance check 18 state the rule
```

Foreman's model check found the old row let a build held while designing resume at building, through the relaunching row, which has no pick guard. Foreman's own model still names the old guard and destination; its coordinator gets the exact before and after when this merges, so the change is handled at its next pin bump.

Tickets: sk-xr6.36

## Evidence

- **Before:** `test_recovery_resume_requires_return_to` failed against the old checker. The checker accepted `target` and `held` as row 37 destinations, with 0 errors.
- **After:** all 36 checker tests pass, including the real factory and three rejection cases.
- **Only row 37 changed:** the old and new factory files parse identically apart from row 37's guard and destination.
- **Stage-log model:** 608 states with no fault and 2,666 with one fault, and no rule broken. All 14 mutations are caught.
- **Gates:** all four pass at 057fefb:
  - `scripts/check.py`
  - the scripts tests
  - the stage-log check and its mutants

## Merge Danger

**Door:** two-way

**Blast Radius:** factory blueprint

This is a cross-repo contract change, and foreman updates to it at its next pin bump.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
