## Summary

A build started on a slot grant is now claimed. Before, both launch paths claimed only tickets whose pickup read `unclaimed`; a ticket with a grant reads `granted`, so it stayed open and docket reported it as stalled while it was being worked.

```diff
 go --self
-  claim each build ticket whose pickup is unclaimed
+  claim each build ticket (primary and --also) whose status is not in_progress

 start (delegated build, after startup is confirmed)
-  claim tickets whose pickup was unclaimed before launch
+  claim tickets whose pickup was unclaimed, granted or waiting_for_slot
+  and whose status was not already in_progress
```

Only `skills/dispatch/scripts/launch.py` (the two claim sites) and its tests change. Pickup and stalled rules in docket are untouched.

## Evidence

Nothing to try by hand: launcher bookkeeping, covered by CLI tests with a fake docket.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_go_self_claims_a_granted_ticket`

  ```text
  AssertionError: Lists differ: [] != [['docket', 'update', 'demo-1', '--status', 'in_progress']]
  ```

  **After:** the ten claim, startup and slot-release tests pass (`Ran 10 tests ... OK`), including a delegated launch that claims granted and slot-waiting tickets after confirmation and skips one already in progress.

- Seen live on 2026-12-21: sk-xr6.43 was started with `go --self` on a grant, stayed open, and the stalled-work check blocked the coordinator until it was claimed by hand.

## Merge Danger

**Door:** two-way

**Blast Radius:** launches

A wrong claim would mark a ticket in progress that no build owns; docket reports that as a stale claim, and the coordinator resets it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
