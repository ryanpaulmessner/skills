## Summary

A pull request waiting for the owner's Approve is the ask. Coordinators must not add an owner hold beside it, because docket shows that hold as a second "Your steps" entry. The skills now say so, and the board check flags such a hold at once.

```diff
 dispatch SKILL.md (Go queue, Hold) and tickets SKILL.md (Owner asks)
-  Open question or step counts as waiting on Ryan. Never add the other or an owner hold.
+  Open pull request, question or step counts as waiting on Ryan. Never add another or an owner hold.

 go-state.py → stale_holds
   hold waits on owner, ticket has an open question or step   → listed at once (as before)
+  hold waits on owner, ticket's pull request is in review    → listed at once,
+                                                               "pull_request_is_the_ask": true
   hold with a plain reason naming the pull request            → not listed
```

## Evidence

- **Before:** new test `test_owner_hold_beside_pull_request_in_review_is_stale_at_once` failed: the hold was not listed.
  **After:** it passes: the owner hold beside a pull request in review is listed, an owner hold on a ticket with no pull request is not, and a plain-reason hold on a ticket in review is not.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 213 tests OK.
- `python3 scripts/check.py` → 68 skills, 0 errors; dispatch SKILL.md 9,763 of 9,800 bytes.

**Not verified:** no fresh-session test of the wording; it is a three-word extension of a rule that already binds, and the check catches a miss.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

A coordinator with such a hold will see it under `stale_holds` and is expected to release it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
