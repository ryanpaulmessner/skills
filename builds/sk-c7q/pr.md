## Summary

A review fix round can now go to the build that is still open. Before, `launch.py round` refused whenever the recorded terminal was live, which is the normal state after a report.

```diff
 launch.py round <ticket>      recorded terminal is…
-  live                          refuse: "inspect recorded terminal"
+  live, idle or done            prepare the round (next brief and report, Fix rounds +1)
+  live, working                 refuse: "build <address> is mid-turn"
   finished                      prepare the round

 launch.py start <ticket>      after round + fill
+  live, idle or done            hc send <address> "Read <round brief> and do what it says."
+                                confirm a new turn started (turn counter above the one before the send)
   finished                      new session in the same worktree (unchanged)
```

- The same terminal is kept: no new session, no new worktree, no second capacity slot.
- `round` and `start` both recheck the terminal's name, folder and ticket label; a build can exit between them.
- A refused send leaves the round prepared, so `start` can be run again.

## Evidence

- **Before:** on sk-rep, `launch.py round sk-rep` printed `launch: inspect recorded terminal: hc get t262`; the findings were sent by hand and the loop record never showed the round.
  **After:** the command-line tests with a fake `hc` and `docket` show one exact send and no `hc run`, the r2 report path and `Fix rounds: 1` in the loop record, a refusal at both checks while the build is working, a retry after a failed send, and a relaunch when the terminal has finished.
- A turn that ended before the send no longer counts as the new round starting: a build at done/turn 4 waits for turn 5.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 288 tests pass, also under Python 3.9.

**Not verified:** a real session. The tests use fakes; the first real fix round after merge is the live check.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Only `launch.py round` and the resume branch of `start`. First launches and finished-terminal rounds take the same path as before. If the send is delivered but the record write fails, inspect the terminal before retrying, as with a manual send.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
