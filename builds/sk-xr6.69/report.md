# Build report: sk-xr6.69

## Changed

- `skills/dispatch/scripts/closeout.py`: read capture pins from the reviewed Evidence section. Accept matching or ancestral pins when the captured-head-to-publish-head diff only touches the allowed docs and test paths. Check the actual merged head, including in linked code checkouts. If source changed, name up to ten paths and give the replacement `Captured:` line. A rename out of source counts as a source removal.
- Keep the original pins in `pr.md`; send the current base and head to GitHub and to docket's existing body check. The pending file still marks an unposted body, but its contents no longer grant an exception: every retry proves the capture again.
- `skills/dispatch/closeout.md`: document when captures carry and when a rerun needs fresh evidence.

Commit: `47c6d66e72326f8bf9b07f8fdebfa892c07e987c`, based on `6538341aac230397d1986f8af09e4bffe7465e00`. Worktree clean. Nothing pushed.

## Evidence

- **Red:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_design_publish_carries_capture` failed before the fix with `2 != 0: refused at check_publish ... recapture the final comparison`, despite main changing only a test.
- **Green:** the same case publishes after a test-only merge, keeps the local body unchanged, and posts the new base and head. `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k carries_capture -k names_source_removed -k compares_capture -k changes_product -k unrelated_capture -k carries_ancestor -k work_capture -k retry_after_documents -k asks_docket_to_check` ran 9 tests, all green. These cover source changes, a source rename into tests, the actual merge result, unrelated same-tree history, the pending retry, and the exact body sent to docket. `docket check` returned `valid: true` with pre-existing ticket warnings.
- Per coordinator decision, updated two negative fixtures that now represent valid carries: `test_work_capture` now refuses a non-ancestor base and separately publishes with the original earlier same-tree base; `test_design_publish` now refuses a non-ancestor head, and `test_design_publish_carries_ancestor_capture_after_report_commit` proves the original report-only difference publishes. The source-merge fixture was preserved and its diagnostic assertion tightened. The existing pending retry tests pass.

## Review notes

### Standards

Ready. The change stays inside the capture validation, tests, and documentation; it adds no workflow states or dependencies. `git diff --check` against the brief base passed. Unrelated closeout operations were outside review scope.

### Spec

Ready. Fixed an early check that could reject a capture before the merge restored its source tree; the merged-head regression went red first. No repository override: the loader validates a closed `x-house` schema in `scripts/check_factory.py`, outside the allowed paths, so supporting a new key is not a loader-only change. A further base move during gates still stops at the existing push guard; rerun and let the capture checks decide whether to recapture.

### Risk

Ready. Capture carry is bounded by Git ancestry and a tree diff, not by the pending file. Real-Git CLI tests prove that a same-tree sibling cannot publish, a source deletion cannot hide in a rename into tests, and a gate retry still posts the exact body validated by docket (fake docket/gh at the command boundary). Live GitHub publication was not run; builds do not publish. No browser work or test-agent terminals were needed.

## Final gate

Ran `closeout.py gate sk-xr6.69` in Herdr terminal `t63c` from the main checkout against the committed worktree. `hc wait t63c` exited 0. Receipt `builds/sk-xr6.69/gates.json` pins `47c6d66e72326f8bf9b07f8fdebfa892c07e987c` and records exit 0 for every command, in this order:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

```text
check_gate sk-xr6.69: ok
gates fix/sk-xr6.69-capture-carry: ok
```

Remaining: coordinator publication and ticket close-out. Gate terminal `t63c` is finished and left for coordinator retirement.
