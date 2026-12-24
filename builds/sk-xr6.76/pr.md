## Summary

If the coordinator dies right after recording your "resume" as done, rerunning the same command now finishes the job: the stop hold is released and the ticket moves again. Before, the rerun was refused and the ticket stayed held.

```diff
 instruct.py outcome <ticket> <id> done
   first time    → write the done note, then release the stop hold (unchanged)
-  already done  → refused: illegal transition done -> done
+  already done  → no new note; finish the release (OUTCOME_TABLE row Done + done)
 release_resumed
+  releases only a hold on a stop that this completion unbound, and only if no stop binds now
```

Tickets: sk-xr6.76

## Evidence

- **Before:** with a fake docket that refused the first release after the note was saved, the rerun failed with `illegal transition done -> done` and the hold stayed.
- **After:** the rerun releases the hold, writes no note and exits 0; a second rerun is a no-op. This holds for a prose resume note as docket chat writes them (the six resumes on 2026-12-22 were all prose), not only `resume <ticket>`.
- Holds that wait on a different or newer stop are left alone; `seen`, `acting` and `paused` on a done instruction are still refused. 16 instruct tests pass.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.
- Reported by the foreman coordinator from fm-0v5.20, which implements the owner-resume step and fails closed until this lands.

## Merge Danger

**Door:** two-way

**Blast Radius:** `instruct.py outcome … done`

A replay can only release a hold that the first completion would have released.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
