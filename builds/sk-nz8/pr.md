## Summary

This is the skills half of docket-8o4: what a coordinator does when a build is stuck behind the gate lock, and when a repo is unparked.

```diff
 dispatch/SKILL.md  Go queue step 4
+  gate_stalled (stuck gate; see go-queue.md)
 dispatch/SKILL.md  wake-ups table
+  [docket] unparked → apply Go queue: go-state, handle needs_attention (incl. gate_stalled), unreported, stale_holds, ready work
 dispatch/go-queue.md  Wake-ups
+  gate_stalled: read holder.command and holder.worktree
+    own build or gate → inspect, stop the hung gate process
+    otherwise → hc send the owning coordinator, or raise to Ryan; never kill blind
 test_go_state.py
+  gate_stalled rows pass through needs_attention intact, board work
```

`go-state.py` needed no change, because it already passes `docket stalled`'s rows through. The `[docket] unparked` line comes from docket-1i9 (backlog). Until that ships, the row is inert.

Tickets: sk-nz8

## Evidence

Nothing to try by hand yet: the live wake needs docket-1i9 and a stuck gate.

- **Before:** on 2026-12-18 a hung docket-window gate held the lock for 11 hours. `docket stalled` showed the builds as "building", and unparking woke nobody.
  **After:**
  - docket PR 357 reports `gate_stalled`.
  - `test_gate_stalled_board_passes_holder_fields_through_as_work` covers `blocked_on_lock` and `running_gate`, and shows go-state hands both to the coordinator with board `work`.
  - The new rule says what to do with them.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.
- **Not verified:** the live unpark wake, which needs docket-1i9.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Coordinator guidance and one test.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
