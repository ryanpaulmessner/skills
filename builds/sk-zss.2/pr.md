## Summary

Dispatch merges a PR when docket allows it with a typed reason (`type_personal` or `type_prototyping`), only at the head docket allowed. After the merge, you get one Inbox notice. Production PRs still wait for your Approve. The merge guard in dotfiles already accepts these reasons (dot-hfs, dotfiles PR 145).

```diff
 closeout.py approved (--pull URL | <ticket>)
   owner_approved / approval_carried / records_only   → as before
+  type_personal / type_prototyping, docket-affirmed for this exact PR and full head
+                                                     → pinned merge command (no owner time)
+  <ticket> form: remember the typed verdict (PR URL + head) in local git metadata; a later owner,
+                 carried or records verdict clears it
   hand-over / queue                                   → still need a direct approval
 closeout.py retire
+  typed verdict recorded and that PR merged at that head into the base
+    → one Inbox notice "Merged by the personal rule" (link, head, how to revert); a retry never posts twice
 verify-merge-approval
+  world, check and mutants cover both typed reasons in both forms of approved
```

Known limit, in `closeout.md`: if you approve the same head between `approved` and the merge, retire still posts the notice. It attributes the merge to the verdict seen before the merge.

Prototyping builds skipping review is split out as sk-zss.4, which waits on docket's routing lookup (docket-p9m.21).

Tickets: sk-zss.2

## Evidence

- **Before:** CLI tests (real git, fake gh and docket) showed `approved` refusing both typed reasons, through both forms of the command, and asking for Approve.
- **After:** those tests pass. So do the refusals for:
  - a bad verdict
  - a missing verdict
  - a notice for a PR or head that doesn't match

  `test_retire_retry_waits_for_the_writer_if_retire_was_killed` failed before the notice lock was added and passes now.
- **Gates:** all five pass:
  - `scripts/check.py`
  - the merge-approval check and mutants
  - the dispatch suite on both Pythons
- **Live check, after merge:**
  - a form-engine personal build merges without Approve, and its notice appears
  - a skills build still waits for Approve

## Merge Danger

**Door:** two-way

**Blast Radius:** merge approval

Typed merges proceed without the owner's Approve, but only when docket says so for the exact head and the guard agrees.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
