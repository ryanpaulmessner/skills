## Summary

After a spec PR merges, its build retires cleanly even when `to-tickets` has turned the spec ticket into the epic. The worktree, merged branch and terminal are removed. The stage log ends on the graph. The epic stays open for its children, with no hold.

```diff
 closeout.py retire <t>
   --close <reason>          → closes the ticket (would close the epic)
   --keep <r> --waits-on <c> → docket refuses: "hold requires a ready approved ticket"
+  --spec-epic               → needs a merged single-ticket build, an open epic and an unfinished child;
+                              cleans up worktree, branch, terminal; ends the stage log; leaves the epic open
```

The coordinator opts in with an explicit flag, instead of retire inferring it. A scratch docket probe showed that docket can tell the ticket is now an epic and list its children, but nothing in its records says which build wrote the spec. Only the coordinator knows that. Having children doesn't switch the mode on, and `closeout.md` step 8 names the command and when to use it. Docket's hold rules don't change.

This fixes the hand cleanup behind docket-p9m.19.

Tickets: sk-xr6.35

## Evidence

- **Before:** retire with a hold failed with `hold requires a ready approved ticket` and left the worktree. The new test failed, because there was no spec form of retire.
- **After:** `test_retire_merged_spec_epic_keeps_the_epic_open` passes. It uses real git with fake docket, hc and gh, and shows:
  - the worktree, branch and terminal are gone
  - the epic is open with no hold
  - the stage log moves only along allowed edges

  Code-ticket `--close` and `--keep --waits-on` pass unchanged. An epic with children whose retire isn't given `--spec-epic` doesn't take this path.
- **Gates:** all seven pass at a6b206b, which merges main 6538341:
  - `scripts/check.py`
  - the stage-log check and its mutants
  - both test suites on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** spec close-out

This adds a new flag, and existing retire paths behave as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
