## Summary

`retire --design-round --discard-design-branch` now retires a design round whose ticket was closed while it ran, and leaves the ticket closed. On 2026-12-21 the docket coordinator closed docket-xg4.41 as already fixed on main; retire then got past `check_retire` and `sync_main` and stopped with `unexpected status for docket-xg4.41: closed`, leaving its worktree and branch.

```diff
 retire <t> --design-round [--discard-design-branch]
-  ticket step: refuse unless open or in_progress       (after sync and other steps ran)
+  check_retire: closed ticket needs --discard-design-branch, else refuse before any step
+  ticket step: a closed ticket is left untouched; result "kept closed"
```

Open and in-progress design tickets behave as before. Close-out step 3 says when the flag is needed.

## Evidence

Nothing to try by hand until a design round's ticket closes early; docket-xg4.41's worktree can be retired with the command above once this merges.

- **Before:** `python3 -m unittest test_closeout.FactoryStageTest.test_discard_design_round_for_a_closed_ticket` (from `skills/dispatch/scripts`) exited 1 with `failed at ticket x-1: unexpected status for x-1: closed`, after `check_retire` and `sync_main`.

  **After:** it exits 0. The prototype tip is archived and the worktree removed. The ticket stays closed, with no update or note, and the stage stays at `design` on the graph.

- `test_closed_ticket_requires_discard_before_retiring_a_design_round`: without the flag, retire refuses at `check_retire` (exit 2), names the flag and leaves the worktree, refs, terminals and loop untouched. Removing the guard made it fail.
- The existing design-round retire tests pass unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** design-round retire

Only a closed ticket's path changes; it used to fail partway, and now completes or refuses up front.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
