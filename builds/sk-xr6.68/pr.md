## Summary

After you pick a design for a build that is still running, `launch.py round` now sends the finishing round on the `after_pick` slot docket grants for it. It used to refuse with `slot granted to after_pick, not fix_round`, and asking for `fix_round` would have put the ticket behind its own grant, so on 2026-12-21 the docket coordinator twice sent the round by hand and logged a recovery (docket-2tn, docket-xg4.35).

```diff
 launch.py round <ticket> --from <file>     (live build)
-  job: fix_round, or step_up
+  job: after_pick when the loop records your pick (launch.py design) and the log is at design
+       fix_round or step_up otherwise, as before
+  confirmed send: stage log design -> build, no recovery event
```

- With an enforced grant, the redeemed job must be that same `after_pick`.
- A `fix_round` grant for such a build is refused, and the loop record and brief are restored byte for byte. A refused send leaves the stage at `design`.
- `launch.py design`, new-terminal after-pick starts and ordinary fix rounds are unchanged.
- The stage-log model gains this path (`AfterPickRound`) and a mutant that deletes its row.

## Evidence

Nothing to try by hand without a live build waiting on a design pick.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_live_after_pick_round_sends_on_existing_grant` failed with `slot granted to after_pick, not fix_round` (exit 2).

  **After:** it passes, with eight companion CLI tests against a fake docket and Herdr: an existing grant, a queued ask, enforced redemption, a rejected `fix_round` grant with rollback, a refused send, and ordinary fix rounds. They check the send, the slot calls, the persisted stages and docket's stage.

- `python3 .claude/skills/verify-factory-stage-log/check.py`: no rule breaks in 848 and 3,167 states. `mutants.py`: every mutant caught, including the new one.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Only rounds into a live build whose design pick is recorded change; every other round asks for the same job as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
