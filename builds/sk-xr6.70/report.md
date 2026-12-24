## Changed

- `skills/dispatch/scripts/go-state.py`: A regular `review.md` or `review-r<N>.md` in the report’s canonical ticket folder now removes the report from `unreported` if its mtime is strictly newer, regardless of the report round. Report and review symlinks still do not count. Publishing, loop-record reviews, research send-backs, and fix-round filtering are unchanged.
- `skills/dispatch/closeout.md` step 2 tells coordinators to save the review at the path from `docket doc path review <ticket> --next`. `skills/dispatch/go-queue.md` describes the same rule.
- `skills/dispatch/scripts/test_go_state.py`: Added the `report-r3.md` regression with newer and older `review.md` files and no `review-r3.md`. With coordinator approval, renamed `test_only_newer_same_round_review_files_cover_the_current_report` to `test_only_newer_review_files_cover_the_current_report` and updated only the superseded cross-round expectation. The same-round, older, equal-time, and slot-wait coverage remains on both board paths.

## Evidence

- RED: `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_newer_review_covers_round_three_even_without_a_round_three_review` failed with `['a-1', 'a-2'] != ['a-2']`: the newer review incorrectly left `a-1` listed. GREEN: the same command ran 1 test, OK.
- `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py`: 66 tests, OK.
- `docket doc path review sk-xr6.70 --next` from the main checkout returned `builds/sk-xr6.70/review.md` as an absolute path. `docket check` returned `valid: true`, no errors, and unrelated backlog/claim warnings.

## Review notes

Reviewed against `6538341aac230397d1986f8af09e4bffe7465e00`.

### Standards

Ready; no findings. The change reuses the existing Python filesystem checks and CLI seam without adding dependencies or workflow state.

### Spec

Ready; no open findings. The coordinator resolved the brief’s conflict with the old cross-round assertion; the test update is limited to that expectation and its name. Only the four allowed paths changed. Docket, closeout execution, launch, and hooks are out of scope.

### Risk

Ready; no open findings. The load-bearing check is that a newer review only counts if it is a canonical regular file inside the same non-symlinked ticket folder. A scratch filesystem probe called the actual `has_newer_review_file` and printed `PASS: canonical cross-round review accepted; noncanonical names, directories and symlinks ignored`. The CLI tests cover strict newer-than and retention of the slot-wait entry. The live coordinator stop hook was not exercised; verification was at the CLI seam that produces its `unreported` input.

## Final gates

Passing HEAD: `5f765a207cffac799e7a399ff2680ac60d8f022b`; worktree clean. One `closeout.py gate sk-xr6.70` invocation from the main checkout in Herdr `t648` ran the following `--gate` commands in order in the build worktree. `builds/sk-xr6.70/gates.json` records exit 0 for all five at that HEAD:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
3. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
4. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

Terminal output:

```text
check_gate sk-xr6.70: ok
gates fix/sk-xr6.70-review-file: ok
```

`hc wait t648` returned exit 0. No test-session terminals started. No remaining build work; publication is with the coordinator.
