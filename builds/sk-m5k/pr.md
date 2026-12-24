## Summary

A coordinator can hand its own `--self` build to a Pi or agy build again with `launch.py brief`, then `start`. Under the current docket this refused every time.

```diff
 LIFECYCLE
   ('prepared', 'adopt')    -> adopt     # legacy parse: no Terminal
+  ('coordinator', 'adopt') -> adopt     # docket: state for an Author: coordinator loop
```

docket now reports `state: coordinator` for a self build's loop. `adopt` had a row only for `prepared`, so `brief` refused with `already attempted`. The other docket states (prepared, launched, round prepared, round launched) were checked against the table, and they already matched.

If the build folder already holds a brief and a report from an earlier build, as docket-6wr's does after its hand switch, `brief` leaves them as they are and writes docket's next pair (`brief-r2.md`, `report-r2.md`). If docket ever names a file that already exists, it still refuses and writes nothing. `launch.md` says the earlier documents stay as earlier rounds.

Tickets: sk-m5k

## Evidence

- **Before:** with the new row removed, the three coordinator-state tests fail with `already attempted`. That's the same refusal the docket coordinator reported for docket-6wr.
  **After:** `test_launch` passes 190 tests, including:
  - `brief` then `start` under `state: coordinator` launches in the existing worktree with HEAD and diff unchanged
  - earlier `brief.md`/`report.md` stay byte-identical and the new brief is `brief-r2.md`
  - an existing next-document name refuses with no writes
  - `start` on a plain self loop still refuses
  - a non-self build still refuses `brief`
- `python3 scripts/check.py`: 0 errors. Both dispatch unittest runs (current and 3.9): 677 tests, OK.

Not verified: the real docket-6wr hand-off. After merge, the docket coordinator runs `launch.py brief docket-6wr --from <fills> --model anthropic/claude-opus-5-5` and then `start`.

## Merge Danger

**Door:** two-way

**Blast Radius:** self-builds

Only the hand-off of coordinator builds changes, in every repo. Other builds take the same paths as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
