## Summary

The coordinator's board check understands docket's coming Go-queue state `needs_design` instead of failing on it, and the dispatch skill says what to do for each reason. Docket will not install its design-dispatch slice (docket-2jf) until this is merged.

```diff
 go-state.py, reading `docket ready --go --json`
-  pickup needs_design            → exit 1 "unknown pickup" (the whole board reads as unknown)
+  needs_design, why pending      → accounted: your open design question is the ask; listed nowhere
+  needs_design, why missing | incomplete | not_approved
+                                 → new output list "needs_design": [{id, why}], board = work
+  needs_design, any other why    → exit 1, names the ticket

 dispatch SKILL.md, Go queue
+  needs_design by why:
+    missing or incomplete → run the design pass, file the kind-design question (to-tickets)
+    not_approved          → read Ryan's answer, re-propose with --supersedes
+    pending               → do nothing; no hold, no step
+  every Go ticket may now also end the turn as needs_design/pending
```

To fit the skill's byte cap the build shortened the neighbouring Go queue bullets (Build, Slots, Hold). The rules are the same in fewer words; see Merge Danger.

## Evidence

- **Before:** a queue row with `needs_design` made `go-state.py` exit 1 (four new tests, five failures).
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 217 tests OK (rerun by the coordinator). Existing output is unchanged when no such ticket exists.
- Fresh sessions given a board with one ticket needing a design and one whose design question is pending: before, 0 of 5 started the design pass (four proposed a plain choice question); after, 5 of 5 did. All ten left the pending one alone.
- `python3 scripts/check.py` → 0 errors; dispatch SKILL.md 9,779 of 9,800 bytes.

**Not verified:** a real `needs_design` row. In a scratch store with docket's build of that slice, tickets stay in Backlog without your Go mark, which an agent cannot set, so the row never appeared; the build checked the new docket's help text instead, which matches. The first real row will come from docket after install.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

The shortened Hold and Slots bullets were not retested with fresh sessions; only the new bullet was. If a coordinator starts adding duplicate holds or capacity holds again, restore the longer wording from this pull request's parent.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
