## Summary

```text
Owner asks directly → new ticket with --owner-request and exact quote
  waiting_for_undo → no work or alert; wait before start or resume
Forwarded request, agent suggestion or build finding → ordinary new; wait for Go
```


## Evidence

- **Before:** `test_waiting_for_undo_is_empty` got 1 (unknown pickup) or 3 (outside queue) on the legacy scan. `test_launch -k undo_window` got generic refusals or actually resumed when only `accounted.kind` indicated Undo. **After:** empty board, exit 4, no ticket listed; start and resume exit 2 with “wait for the undo window to end” and no loop change.
- **Chat:** Five fresh read-only sessions per version, same two cases. Before, all five said the creation syntax was missing. After adding the source rule, direct request with exact `--owner-request 'file a bug: the footer overlaps on narrow windows'` and ID/Undo notice: 0/5 → 5/5. Coordinator files build follow-up with ordinary `docket new` and waits for Go: 0/5 → 5/5.
- `python3 scripts/check.py`: 68 skills, ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 378 tests in 166.585s, OK.
- No live trial: installed docket lacks docket-79v.2. CLI tests used the existing fakes and ticket contract; no real tickets created.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Coordinate rollout with docket-79v.2. Earlier docket versions lack the chat flag. Docket still owns timing and approval state.

Safe to merge before docket-79v.2: until docket ships the state, nothing produces `waiting_for_undo`. The chat line names a flag the installed docket does not have yet; a chat session that tried it today would get docket's unknown-option error and nothing filed.

**Not verified:** the real flag and the real 30-second state; both need docket-79v.2 merged and a chat session.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
