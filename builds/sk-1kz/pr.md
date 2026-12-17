## Summary

One ask to the owner is now one record on his screen, worded as what he should do. Before this, close-out created a step or question and then held the ticket on the owner; docket shows an owner hold as a step of its own, so he got a second action carrying the coordinator's private note.

```diff
 closeout.py retire <ticket> --keep '<reason>'
   --step '…' [--copy CMD] [--then …]
-    create the step ; hold --waits-on owner --reason '<reason>'
+    create the step ; note the reason on the ticket ; no hold
   --question '…' [--option …]
-    create the question (title = the keep reason) ; hold on the owner
+    create the question (title and ask = the question text) ; note ; no hold
+  an owner hold already on the ticket is released
+  ticket already has a different open question or step
+    → exit 2 "reuse or finish <id> first", nothing created
   --waits-on <ticket>    unchanged: holds on that ticket

 dispatch SKILL.md and tickets SKILL.md
+  One ask, one record. An open question or step already counts as waiting
+  on the owner; never add the other, or an owner hold.
+  An owner hold is for a fact only he has, when no question or step exists.
+  He sees its reason as an action: write his instruction, not your note.
+  Say what to open, do and expect in plain words; no ticket shorthand.
-  stale hold: file an owner step/question and re-hold with --waits-on owner
+  stale hold: file a step or question and release the hold
```

Docket's half (letting a hold point at an existing ask) is docket-s1m.

## Try it

Nothing to run by hand. After merge, the next time close-out needs something from you, you should see a single step or a single question for that ticket, and no step that tells you to go and answer a question.

## Evidence

- **Before:** 11 failing tests, including the duplicate hold, the coordinator's note used as a question title, and a conflicting ask returning 0.
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 175 tests, OK. Covers: one step and no hold; one question and no hold; reason noted; existing owner hold released; an open question refusing a new step and the reverse, with the existing id; retry reusing the same ask; a second ticket's conflict refusing before anything changes.
- Fresh sessions, a build needing the owner to choose between two options: before, 5 of 5 planned two records (a question and a hold); after, 5 of 5 planned exactly one question.
- Fresh sessions needing only a fact from the owner: before, 3 holds with no target and 2 steps; after, 5 of 5 one owner hold worded as an instruction ("Open Settings > About on your phone and tell me which version appears.").
- `python3 scripts/check.py` → 68 skills, 0 errors. Dispatch `SKILL.md` is 9,775 of 9,800 bytes.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Close-out no longer holds a ticket that waits on a step or question; docket already counts such a ticket as waiting on the owner. This pull request and 70 and 71 edit neighbouring lines, so the later ones get main merged in and their tests rerun before merging.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
