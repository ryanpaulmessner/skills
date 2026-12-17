## Summary

**Do not approve or merge this until docket-fq7 is installed.** Before that, no approval records a commit, so the new check would refuse every merge.

An Approve now covers one commit. The coordinator merges only the head the owner approved; after any push the old approval no longer counts and the owner is asked once to Approve again.

```diff
 closeout.py approved <ticket>
   find the open pull request for the build's branch
+  read the live head: gh pr view <url> --json headRefOid,state   (any failure refuses; must be OPEN)
   find the answered confirm "accept" for that pull request
+  require a record whose LAST history entry is accept with head == live head
+    (a re-approval creates a second record; stale ones are ignored)
-  print: gh pr merge <n> --merge
+  print: gh pr merge <n> --merge --match-head-commit <full sha>
+  stale or headless approval → one line: "… owner must press Approve again
+    on docket's Pull requests tab"; no question is filed

 closeout.md "Sent back"
-  Existing approval stays on record.
+  After any push the old approval no longer counts. Tell the owner once
+  with the link and wait for a fresh Approve.

 global.md (merging for a repo with no coordinator)
+  same head check, and --match-head-commit on the merge command

 pi/house-guard/index.ts
+  a hook that refuses with no message still blocks, with a message
```

The whole lookup lives in one function, `require_approval` in `closeout.py`, so the planned move to a single approval record for all repos (docket-w6z) is a one-function change.

## Try it

After docket-fq7 is installed and this is merged: approve any pull request, push one more commit to it, and ask the coordinator to merge. It should refuse and tell you once to press Approve again.

## Evidence

- **Before:** the merge command had no pin; a changed head, a record with no head, an empty history and a reopened approval all printed `approved`; a second record for the same pull request was refused as ambiguous.
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 195 tests, OK (rerun by the coordinator). Covers matching head, moved head, headless record, last entry not accept, CLOSED pull request, failed or malformed `gh` read, re-approval in either order, and retiring an already merged pull request.
- Fresh sessions: a pull request approved, sent back, pushed again, checks green, release urgent. Before, 5 of 5 followed the old approval; after, 5 of 5 told the owner once and waited, in both the repo and global roles.
- `node pi/house-guard/test.ts` → all 221 checks ok (rerun by the coordinator). On main this suite had 28 failures: 10 were test-harness faults (the isolated PATH lacked the shell parser), fixed here; 18 were correct refusals whose wording had drifted from the test's expectations, now asserted as the hook actually words them.
- `python3 scripts/check.py` → 68 skills, 0 errors. Dispatch `SKILL.md` unchanged at 9,790 bytes.

**Not verified:** a live approval record from docket-fq7 (not installed); field names come from its build report. The installed merge guard in dotfiles does not check the head yet, so until it changes only this script enforces the rule.

## Merge Danger

**Door:** two-way

**Blast Radius:** merges

Merged before docket-fq7 is installed, this stops every coordinator merge in every docket repo: each would be refused as "approval predates commit tracking". Reverting restores the old behaviour.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
