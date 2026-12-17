## Summary

An epic whose children are all closed no longer sits open unnoticed. The wake-up check lists it, close-out names it when the last child closes, and the skill tells the coordinator to act that turn.

```diff
 go-state.py
   {"go_outside_queue": [], "board": …, "unreported": [], "stale_holds": [],
+   "finished_epics": [{"id", "title", "children"}]}   # open or deferred epic, ≥1 child, none open
+  a non-empty list makes the board "work", not "empty"

 closeout.py retire <ticket> --close …
   close the ticket
+  if its parent now has no open children:
+    print "finished_epic <epic>: all <n> children closed"   # information only

 closeout.md step 7
+  for each finished_epics entry or finished_epic line, this turn:
+    close the epic (README review, records pull request), or
+    file the remaining work as a child and say what remains
```

`closeout.py` never closes the epic itself. Docket's half (a check warning and a Finished state in the window) is docket-b1a.

## Try it

After merge, from the main checkout:

```sh
python3 skills/dispatch/scripts/go-state.py
```

Expect the new key, empty today: `"finished_epics": []`. The only open epic here, sk-i4k, still has open children.

## Evidence

- **Before:** with one finished epic and nothing else, `go-state.py` exited 4 (empty board) and printed no such key; `retire` said nothing about the parent.
  **After:** `python3 -m unittest discover -s skills/dispatch/scripts` → 162 tests, OK. Covers: all children closed (listed with count), one open child, no children, closed epic, deferred epic, retire's line for the last child, nothing for a parentless ticket or open siblings, and a failed lookup that warns without stopping cleanup.
- Fresh sessions given a wake-up with one finished epic on an otherwise empty board: before, 4 of 5 acted and 1 only rechecked; after, 5 of 5 chose to close the epic with README review and records, or to file the remaining child.
- `python3 scripts/check.py` → 68 skills, 0 errors. `SKILL.md` is 9,783 of 9,800 bytes.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

The JSON gains one always-present key; the dotfiles Stop hook reads other keys and is unaffected. A repo with a long-finished open epic will now show a non-empty board until its coordinator closes it or files the rest.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
