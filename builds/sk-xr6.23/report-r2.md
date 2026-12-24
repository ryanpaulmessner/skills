# sk-xr6.23 — Regate before merge; keep parallel publishing

Merged local main `39de35c` into the build branch at `a2b106825c3af8daf273267d7231ff99e8e801e9`. Kept main’s Sent back, `tip-merge`, and approval procedures. Removed the round-one publish-order rule and launch pointer; shared-path builds can still publish in parallel. The only change relative to the merged main is in `skills/dispatch/closeout.md`: for a solo build, if the remote base differs from the `gates.json` base or either is unknown, run detached `regate` before `approved`, even if Git can merge cleanly. Repeat if the base advances before merge. A PR that is merely behind keeps its head unchanged.

Main already has both PR #269 fixture fixes. The merge adds no fixture diff. The original cherry-pick (`93e84c8`) remains in the first-parent history of the requested merge, but its patch is already on main and does not ship again.

## Evidence

- Five fresh Pi sessions chose `regate` before `approved` for a clean but stale merge, also chose it with an unknown base, said to repeat it if the base moves again, and left the PR head unchanged. Result: **5/5**. Stopped scratch sessions: `t6dz`, `t6f0`, `t6f1`, `t6f2`, `t6f3`.
- The round-one replay (`evidence/replay.py`, 17 observed vs. 12 projected resolutions) evaluated publish order, which the owner did not choose. It is background only. Regating does not promise fewer Git conflicts or a single approval after a real conflict changes the head.
- Regating catches clean integrations that break tests: round one reproduced #268’s clean merge into `674cd37`, where the score test passed on that base but failed with `KeyError: 'to'` on the combined tree. The other #269 fixture failure was already present on #246’s recorded sent-back head, so it is not evidence of a merge-only failure.

## Review notes

- **Standards — Ready.** Reviewed against the brief’s base and against the merged main. `git diff --check 39de35c...HEAD` is clean; the old-base diff includes unrelated whitespace inherited from main’s patch fixture. No new executable code or Critical/Important findings.
- **Spec — Ready.** Only the owner-selected pre-merge rule remains. Main’s instructions and parallel publishing are preserved. No docket or approval changes.
- **Risk — Advisory rule only.** No CLI or merge-guard change. The merge is still head-pinned, not atomically base-pinned; a coordinator who sees another base move must repeat the check. No live merge was attempted.

## Final gates

On resumed gate terminal `t6fv`, at the requested `a2b106825c3af8daf273267d7231ff99e8e801e9`:

```sh
hc run --bg --label ticket=sk-xr6.23 --label scratch=1 --name regate-r2-gate-resumed --cwd ~/dev/utils/skills nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.23 --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

`hc wait t6fv` returned exit 0. Output: `check_gate sk-xr6.23: ok`; `gates feat/sk-xr6.23-merge-order: ok`. The receipt records exit 0 for all five gates. The first attempt (`t6f4`) timed out in the default-Python dispatch suite; `t6ff` was stopped when the work paused. The resumed run passed without changes.

Worktree clean. The receipt's `base` (`fb7df033`, `local_tracking_ref`) is the cached remote tip at the resumed run, not an ancestor of the requested test HEAD; the merge parent is `39de35c`. The five passes apply to the exact tested HEAD, not to an integration with the newer tip. The coordinator owns publication and any newer-base integration checks.
