# Review: sk-6us (report read 2026-12-21, coordinator t5c8)

Status: sent back for a merge round before a full review. The branch (head b61ef87) conflicts with main 818a106 in six files: `skills/dispatch/closeout.md`, `launch.md`, `recovery.md`, `scripts/closeout.py`, `scripts/test_closeout.py`, `scripts/test_launch.py`.

## Spec
- Report read in full. It covers the three parts of the ticket: new builds go in `<checkout>-worktrees/<build name>`, a dry-run sweep (`worktree_sweep.py`) with `--apply` and `--move`, and a retire that sweeps only its target and keeps unpushed tips, untracked files and worktrees other terminals are using.
- The report says nothing was applied or moved on a real repo, and that 95 legacy worktrees named by loop records (skills 21, docket 74) are left for a separate ticket.

## Standards
- Not judged yet. `retire` changed on main in five merged tickets since this branch was cut (sk-xr6.40, .46, .57, .59 and `--keep --waits-on`), and launch changed in four (name rule, sk-xr6.52, .53, .34).

## Risk
- Not judged yet. This change removes worktrees and branches; the full review after the merge runs the Risk axis and checks the sweep's keep rules against real Git state.
- To check then: whether the new worktree location changes anything docket or the stop hook derives from a worktree path (docket-nwi.42 is the related open defect).

## Next
- Merge round written: `/tmp/claude-1000/s/906883103310/scratchpad/round-6us.md`, waiting for a `fix_round` slot. Full review on the round's report.
