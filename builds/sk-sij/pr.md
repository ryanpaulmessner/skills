## Summary

`launch.py round` works again on a build that has been resumed or restarted. When a round can't start, it now says so plainly.

```diff
 prepare_round
-  strip Coordinator|…|Launch|Terminal, then append Previous terminal   # a second one if it existed
+  strip …|Terminal|Previous terminal, then append Previous terminal    # exactly one
-  print brief path
 main: round --from FILE
   start(round_guard)
+    on commit: print brief path
   on refusal before commit
     restore loop.md byte for byte (sk-69t)
+    "…; round rolled back, loop.md unchanged; when the cause clears, rerun: launch.py round <ticket> --from <FILE>"
```

docket-sh3.7 hit this twice. Its loop already had `Previous terminal` from an earlier resume, so the round wrote a second one, and the loop parser refused it (`duplicate or empty Previous terminal`). The round then rolled back, but it had already printed a `brief-r2.md` path, so the round looked written. A loop that already has duplicates heals on its next round.

Tickets: sk-sij

## Evidence

- **Before:** the new tests fail. A round on a loop with `Previous terminal: t8` leaves `['t8', 't9']`, and a round refused at `limit reached` prints the brief path with no rollback hint.
  **After:**
  - `test_round_on_loop_with_previous_terminal_writes_one` passes.
  - `test_refused_round_at_start_rolls_back_with_rerun_hint` passes: stdout empty, the reason and the rerun command on stderr, loop.md byte-identical, no brief-r2, no `hc` or `docket stage` calls.
  - `test_resume_parked_build` had encoded the bug by expecting `['t9', 't10']`. It now expects `['t10']`.
- Dispatch suite: 679 tests OK under the current Python and 3.9. `python3 scripts/check.py`: 0 errors. `verify-factory-stage-log` passes as a gate after merging main (exit 0 on the known baseline since sk-xr6.8).

Not verified: the real docket-sh3.7 round. The docket coordinator reruns it after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** rounds

Fix rounds in every repo. A refused round now prints nothing on stdout. A successful one prints the brief path just before the terminal address, as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
