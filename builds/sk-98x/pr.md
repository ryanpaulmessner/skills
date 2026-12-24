## Summary

`closeout.py approved` accepts docket's `records_only` verdict, so a tickets-only pull request into the work branch of a project with `records_merge = true` merges after its required checks, without the owner's Approve. Every other PR still needs Approve, and `hand-over` and `queue` still refuse `records_only`.

```diff
 require_approval(a, url)
   record = docket pull show <url>
-  require record.approved and record.reason == owner_approved and record.head == PR head
+  allowed = {owner_approved, records_only} if a.command == approved else {owner_approved}
+  require record.approved and record.reason in allowed and record.head == PR head
+  if record.reason == records_only: require approved_at is null or absent
   print gh pr merge <n> --merge --repo <o/r> --match-head-commit <sha>   # unchanged, never --auto
```

Docket decides `records_only` (docket-0my: every changed path under `tickets/`, target is the work branch, the full file list was read, required checks pass). The dotfiles merge guard already accepts it (dot-27u, dotfiles PR 123). Until docket's half is installed, docket never prints `records_only`, so nothing loosens yet.

Tickets: sk-98x

## Evidence

- **Before:** the new `test_approved_records_only` and `test_records_only_merge_logs_integrate` were refused with "owner must press Approve".
  **After:** both forms of `approved` print the pinned merge for `records_only` with `approved_at` null or absent. It is refused with `approved_at` set, a moved docket head, a moved PR head, `approved: false`, and the reasons `records` or `Records_only`.
- `test_hand_over_and_queue_refuse_records_only` passes on the old and new code, which pins the unchanged behaviour.
- verify-merge-approval: `check: no rule breaks` over 27,009 docket answers. Exactly 5 are accepted by each guard (3 `owner_approved`, 2 `records_only`). `mutants.py`: 22 of 22 caught, including "accepts records_only with approved_at set" in both closeout and the guard.
- `node pi/house-guard/test.ts`: all ok (428), with the records cases against the installed dotfiles hook.
- The dispatch suites pass on the current Python and on 3.9 (719 tests each). `python3 scripts/check.py`: 0 errors.

No Try it: no live records PR can run until docket's half is installed.

## Merge Danger

**Door:** two-way

**Blast Radius:** merge guard

This loosens the merge guard for one verdict at the exact pinned head. A revert restores owner-only merges. Note: docket's local commit cbfea9bf would count `builds/` as records too; if it lands, closeout.md's "changes only `tickets/`" line needs `builds/` added.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
