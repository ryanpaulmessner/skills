## Summary

A build stuck after three fix rounds no longer starts on Fable while Anthropic is out of credit. If a step-up already failed that way, one command continues it. On docket-1ph.4 (2026-12-23), `launch.py round` started Pi on `claude-fable-5-2` even though every Anthropic model was marked for `credit balance is too low`. The terminal failed at once, and every recovery command then refused or looped until the coordinator held the ticket.

```diff
 launch.py round, stuck review (fix rounds > 3)
-  always the newest Fable, job step_up
+  newest Fable if it isn't marked limited (job step_up)
+  else stay on the recorded model, or the first unlimited fallback (job fix_round), and say so
+  all limited: the existing refusal and question
 launch.py restart <ticket>
+  reuses an outstanding step_up grant when the Pi terminal is gone, the round HEAD is unchanged,
+  there is no report, and startup failed or the round's model is marked limited; once only
 models.md: Stuck review documents both
```

Tickets: sk-xr6.87

## Evidence

- **Before:** with the newest Fable marked limited, a stuck round asked for `step_up` and started on it. A record shaped like docket-1ph.4's (startup confirmed, terminal gone, no report) gave `slot granted to step_up, not resume` from `restart`.
- **After:** the stuck round stays on an unlimited model and asks for `fix_round`. `restart` on the docket-1ph.4-shaped record redeems the original `step_up` grant on an unlimited Pi model and logs `recovery`. Without the limit mark, it still refuses. A second attempt on the same brief refuses. 14 stuck and step-up tests pass.
- **Review:** round 1 accepted only a recorded startup failure, which docket-1ph.4 doesn't have; round 2 fixed that.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** model choice for stuck-review rounds, and `restart` for a stopped step-up

Rounds whose Fable isn't limited behave as before. `restart` changes only for a ticket holding a `step_up` grant.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
