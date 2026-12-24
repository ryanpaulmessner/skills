## Summary

`launch.py round` can now send a fix round to a design round (a build that produces mockups only). Before, it refused twice: `prepared()` rejected any round for a design build outright, and behind that, `start()` validated the continued brief as if it were a product build and rejected the mockups-only design line. Runner row 8 (design review found problems) could not run. Foreman confirmed the second refusal with a probe of the real validator.

```diff
 launch.py round T --from FINDINGS      # T is a design round
-launch: design round; inspect builds/T/loop.md              (exit 2)
+t10                                    # the round starts; the build stays in the design stage
```

- A mockup fix round is accepted in exactly the terminal states where a product build's fix round already is: a finished or gone terminal starts a new one; a live terminal is sent to only when it is the recorded one and idle or done. Mid-turn, blocked, errored, mismatched or competing terminals still refuse.
- The mockups-only line is accepted on a continuation only when it is already the loop's sole Design record. A product build still cannot record or run on it, and first launches keep their rules.
- Slot, hold, pickup and worktree checks are unchanged.

## Evidence

Nothing to try by hand: launcher behaviour for the runner and coordinators.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_round_starts_after_a_finished_design_round` exited 1; `round --from` returned 2 with `launch: design round; inspect …`. With only that refusal removed it still returned 2 with `Design: expected … TICKET QUESTION PROPOSAL OPTION`.

  **After:** the round returns a new terminal, keeps the mockups-only line and stays in `design`.

- Seven focused CLI tests pass: a finished design round, a granted fix round sent to an idle design terminal, an unchanged product round using its current pick, and refusal to record or start a product build with the mockups-only line.

Not verified: a live runner or a real design round; the tests use the suite's fake docket and Herdr.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every fix round goes through `launch.py round`. Product rounds take the same path as before; the tests above hold that.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
