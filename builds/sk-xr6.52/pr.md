## Summary

When the real build starts after the owner picks a design, the factory runner now gets the slot that pick is owed, and the design round's runner records survive. Runner row 11 launches in three steps (`prepare`, `fill`, `start`), but `launch.py` took the ranked `after_pick` slot before preparing only under the one-step `go --from`. In the three-step path `start` asked late and could refuse. Separately, `prepare` rewrote `loop.md` keeping the stage log but dropping the `Runner:` lines, so the design round's agent records were lost.

```diff
-launch.py prepare T --name N --branch B
+launch.py prepare T --name N --branch B --from FILLS   # same file later passed to fill
 launch.py fill T --from FILLS
 launch.py start T
```

- `prepare --from` uses the same early `after_pick` admission as `go --from`. If the slot is waiting, `prepare` returns having written nothing: no loop rewrite, no worktree, no brief. Rerun the same command on the grant.
- `prepare` now keeps every `- Runner:` line by prefix, in order, alongside the stage log, so new record kinds need no launcher change.
- `prepare` without `--from`, a coordinator's `go`, `start`'s own checks and docket's slot ranking are unchanged.

## Evidence

Nothing to try by hand: launcher behaviour for the runner.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_prepare_real_build_preserves_design_runner_receipts_in_order` found `[]` instead of the three original lines.

  **After:** passes, including a record kind the launcher has never seen.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_split_real_build_after_pick_takes_ranked_slot_before_prepare` failed with `0 != 2: Preparing worktree`.

  **After:** passes: a waiting ask leaves the old loop byte-identical; a granted ask carries `prepare`, `fill`, `start` through `design -> build` with no second ask at `start`.

- Eight focused CLI tests pass together, including a manual `go` asking before prepare, a mockup revision using `design_round` rather than `after_pick`, and `start` refusing a `new` grant in place of `after_pick`.

Not verified: a live foreman run or a real owner pick. Foreman must add `--from` to its row 11 `prepare` call.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every launch goes through `launch.py`. The slot change applies only when `prepare` is given `--from`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
