## Summary

`closeout.py retire` now removes the scratch and test terminals a build started, wherever they are, so the coordinator removes none by hand.

```diff
 brief-template.md, Standing rules
+  Start every terminal with `hc run --label ticket=<id> --label scratch=1`

 closeout.py retire, remove-terminals step
   the build's terminal and its children          -> removed, as before
+  any terminal labelled ticket=<id> and scratch=1 (labels confirmed with hc get)
+    finished -> removed
+    live     -> retire refuses, naming it, before anything is removed
+  a terminal with only one of the labels, or none -> never touched
-  remove_terminals t1cw: ok
+  remove_terminals t1cw: ok removed t1cw t1cx
```

## Evidence

- **Before:** after two builds the coordinator removed 14 leftover probe and test terminals by hand and found two more a day later, one still listed as a coordinator. As tests: finished labelled terminals survived retire; a live one would have been removed.
  **After:** each test failed first and now passes: labelled finished terminals are removed and named; a live one refuses with nothing changed; single-label and unlabelled terminals survive; a child that is also labelled is removed once; retire with no scratch terminals is unchanged.
- Against real Herdr, read-only: the build left one labelled, finished `sleep 1` terminal (t1cx) in its own space with no parent; the new lookup returned the build terminal and t1cx.
- 148 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** no real removal yet. Retiring this ticket after merge is that check: it should print `removed t1cw t1cx` and leave no terminal labelled for the ticket.

## Merge Danger

**Door:** two-way

**Blast Radius:** close-out

Removal needs both labels on the retiring ticket, and only finished terminals are removed. Terminals from builds started before this change carry no scratch label and are left as they are.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
