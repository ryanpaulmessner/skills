## Summary

Wayfinder map tickets that have Go no longer show in the coordinator's queue as builds. The session that owns the map works them.

```diff
 go-state.py
+  pickup "map" accepted (docket-pvj will send it)
+  unclaimed / waiting_for_slot + a wayfinder:* label → "map"     # fallback until docket-pvj ships
+  "map": [{id, title}] listed separately; never work, never in board, never go_outside_queue
 go-queue.md
+  map pickups are the map session's: don't launch, hold or count them;
+  until docket-pvj, hold with --waits-on <map id>, never --waits-on owner
```

Tickets: sk-ko3

## Evidence

Nothing to try by hand until docket-pvj ships, or until a map ticket gets Go without a hold.

- **Before:** on 2026-12-18 map sk-0kq's children showed as `unclaimed` and `waiting_for_slot`, and they triggered ready and recheck wakes. Holding them with `--waits-on owner` gave Ryan three meaningless Your steps.
  **After:** 4 new tests in `test_go_state.py`:
  - a `map` pickup;
  - the label fallback for `unclaimed` and for `waiting_for_slot`;
  - the map epic, which is neither stalled nor unclaimed;
  - a wayfinder Go mark, which isn't counted as outside the queue.

  All 49 tests pass.
- Read-only against real docket: `docket stalled --json` lists no map ticket.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9 (602 OK each).

## Merge Danger

**Door:** two-way

**Blast Radius:** small

go-state's output gains a `map` key when it isn't empty. Labels that aren't a list fail closed. docket-pvj does the rest:
- map tickets already held keep their holds;
- docket's own board fields still pass through unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
