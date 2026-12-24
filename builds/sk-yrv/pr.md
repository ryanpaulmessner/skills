## Summary

Coordinators start exactly what docket grants them: a grant arrives as a notice, or they find it in their own `docket capacity` read. Slot holds and `next`/`remaining` arithmetic are gone, and the docs explain the 10-minute lapse, the requeue and the pause. This follows sk-sj4's grant-only launcher.

```diff
 go-state.py
+  --grants   report docket's granted entries in this coordinator's scope; a grant is board work even on an empty board
   (plain board read)   unchanged, and never reads capacity: docket treats a capacity read as an acknowledgement
-  slots from next / remaining
 SKILL.md, go-queue.md, launch.md
+  on a grant (notice or own read): start the matching ticket and job
+  a grant lapses after 10 minutes → requeued; a project read clears the pause
-  file a slot hold / capacity-condition hold for design rounds
+  design rounds and finishing jobs without a grant are slot waits
```

Tickets: sk-yrv

## Evidence

- **Before:** `test_reports_capacity_grants_even_when_the_board_is_empty` exited 4 with no grant, on both board paths.
- **After:** that test and the scope test pass. In the scope test, another coordinator's grant is no longer reported. A passive board read never calls capacity: the fake capacity endpoint fails if called, and the read still succeeds.
- **Docs drill** (five fresh readers each time):
  - With the old docs, 0 of 5 could explain the lapse and the pause.
  - With the new docs, 5 of 5 could, and they waited correctly for design rounds.
- **Gates:** all pass.
  - `scripts/check.py`
  - `pi/house-guard` tests
  - dispatch suite, on both Pythons

Follow-up sent to dotfiles: `stalled-go.py` counts only `waiting` entries. It should count `granted` entries too, or it can call a granted ticket stalled.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Coordinators in every repo follow the new grant rules.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
