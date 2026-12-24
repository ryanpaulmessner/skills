## Summary

When a project's work branch differs from GitHub's default branch, sync-main keeps the main checkout on the work branch and fast-forwards it, so tickets stay on disk there. Projects whose work branch is the default behave as before.

```diff
 sync-main
-  require main checkout on default branch
-  if work != default: fetch work only; leave the checkout unchanged
+  require_checkout(work if work != default else default)   # refuses; never switches branches
+  fast-forward the checkout's branch (same transaction for both cases)
 closeout retire -> sync_main
-  skipped when the work branch is separate
+  always runs sync-main
```

Tickets: sk-4ue

## Evidence

- **Before:** `test_work_branch` asserted that a staging-work, production-default sync leaves the main checkout on production, untouched.
  **After:** `test_work_branch_fast_forwards_checkout` keeps the checkout on staging, fast-forwarded, with identical local records dropped. `test_work_branch_refuses_default_checkout` refuses a checkout on production with `expected work branch staging`. `test_default_work_branch_keeps_default_checkout` pins the equal-branch path.
- Four closeout test fixtures that switched the checkout back to `main` now stay on the work branch, as the new contract requires (listed in the build report).
- Dispatch suites: 719 tests OK on the current Python and on 3.9. `python3 scripts/check.py`: 0 errors. verify-factory-stage-log: no rule breaks.

No Try it: nothing a user runs changes until a project with a separate work branch syncs.

## Merge Danger

**Door:** two-way

**Blast Radius:** separate-work-branch repos

Every repo whose work branch differs from default must have its main checkout on the work branch before its next sync, retire or records run; otherwise those refuse. Today that's docket (work branch `feat/docket-dnc.37.3-split-desk`, checkout on `main`). Its coordinator has been told. `check_install` still requires installs to be on origin's default, as closeout.md says.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
