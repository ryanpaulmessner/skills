## Summary

`publish` no longer fails at the pull request step for a ticket that waits on a blocker. Docket refuses a review hold while a ticket has an open dependency, so publish used to stop at `failed at pull_request` with "hold requires a ready approval". Now it skips the hold for that ticket and says the PR is the ask.

```diff
 publish
   open or reuse the pull request
   for each ticket
+    open local or cross-repo blocker?  → no hold; print "<ticket> waits on <blockers>; the pull request is the ask"
     place the review hold              → any other refusal still fails publish
```

Tickets: sk-c5p

## Evidence

- **Before:** `test_publish_uses_the_pull_request_as_the_ask_for_a_blocked_ticket` exited 1 at `failed at pull_request`, and the hold was refused.
- **After:** four CLI tests pass, using a fake docket and GitHub. They cover:
  - an open local blocker and an open cross-repo blocker: PR created, exit 0, one explanatory line
  - closed dependencies: the hold is placed as before
  - an unrelated hold refusal: still a nonzero exit
- Gates: `scripts/check.py`, and the dispatch suite on both Pythons, pass.

`closeout.md` step 6 gains the blocked-ticket case. Docket's hold and merge-order rules don't change.

## Merge Danger

**Door:** two-way

**Blast Radius:** publish

The only new skip is a hold docket would refuse anyway.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
