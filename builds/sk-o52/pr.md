## Summary

```diff
 instruct.py stop
-  docket hold <ticket> --reason '<stop reason text>'            # re-scope hold, matched by text
+  docket hold <ticket> --waits-on instruction:<stop id> --reason '…'   # docket-b34 target
 instruct.py outcome … done (the resume)
-  release if waits_on == rescope and reason text matches
+  release if waits_on == instruction:<that stop id>
 go-state.py
-  filter stop-held tickets out of the board by reason text
+  trust docket's stalled board (it accounts for instruction holds itself)
```

Tickets: sk-o52 (follows sk-y87; needs docket-b34, installed at 7610e467)

## Evidence

- **Before:** `test_stop_holds_without_owner_step_until_resume` got `rescope`, not `instruction:<id>`; the board test read holds it no longer needs.
  **After:** both pass; editing the reason does not block release; a hold with a different target survives.
- Scratch docket, hold backdated 90 minutes: no step, `docket stalled` board empty with the ticket `held`, go-state exit 4 (nothing to do).
- `python3 scripts/check.py`: 0 errors. Dispatch unit tests: 465 OK.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Dispatch

Needs docket with instruction targets (installed). Holds placed in the older owner or re-scope forms are not released on resume; release those by hand.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
