## Summary

```text
Owner asks directly → new ticket with --owner-request and exact quote
  waiting_for_undo → no work or alert; wait before start or resume
Forwarded request, agent suggestion or build finding → ordinary new; wait for Go
```

Tickets: sk-hgk

## Evidence

- **Before:** `test_waiting_for_undo_is_empty` got 1 (unknown pickup) or 3 (outside queue) on the legacy scan. `test_launch -k undo_window` got generic refusals or actually resumed when only `accounted.kind` indicated Undo. **After:** empty board, exit 4, no ticket listed; start and resume exit 2 with “wait for the undo window to end” and no loop change.
- **Chat:** Five fresh read-only sessions per version, same two cases. Before, all five said the creation syntax was missing. After adding the source rule, direct request with exact `--owner-request 'file a bug: the footer overlaps on narrow windows'` and ID/Undo notice: 0/5 → 5/5. Coordinator files build follow-up with ordinary `docket new` and waits for Go: 0/5 → 5/5.
- `python3 scripts/check.py`: 68 skills, ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 378 tests in 166.585s, OK.
- No live trial: installed docket lacks docket-79v.2. CLI tests used the existing fakes and ticket contract; no real tickets created.

## Merge Danger

**Door:** two-way

**Blast Radius:** dispatch

Coordinate rollout with docket-79v.2. Earlier docket versions lack the chat flag. Docket still owns timing and approval state.

## Review notes

- Standards: no findings. Existing CLI seams and launch lifecycle preserved. Commits `7214ff7`, `941ecb1` against `00482ae`. Commit checks warned about unrelated sk-rsv (no Go, claimed without a running build).
- Spec: no findings. Covered summary and legacy boards, both resume reads and first launch. Chat keeps build discoveries with the coordinator.
- Risk: no open findings. Mixed-board CLI probe with a waiting ticket plus an unclaimed ticket returned `0 work`; replacing the latter with an unknown pickup returned `1 unknown pickup for a-2`. Live flag and timer unverified as noted above.
- Scratch sessions killed, ready for coordinator removal: before t29f t29g t29h t29j t29k; after t29m t29n t29p t29q t29r.
