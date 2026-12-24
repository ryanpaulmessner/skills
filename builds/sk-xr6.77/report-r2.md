# sk-xr6.77 — review fix

## Changed

`skills/dispatch/scripts/go-state.py` now checks native status, live state, and address uniqueness only for terminals recorded in candidate builds’ `loop.md` files. An unrelated terminal with a new status or duplicate address no longer blocks the wake. Invalid listing structure, missing address/state fields, and unknown or duplicate candidate rows still fail closed. The remote-machine check is unchanged.

`skills/dispatch/scripts/test_go_state.py` covers the same `waiting` status on unrelated and candidate terminals, duplicate addresses in both cases, and an unrelated row missing its state. This round does not change which stopped builds should appear on the board.

## Evidence

- Red at `34a59e2`: `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_unknown_native_status_only_matters_for_a_recorded_terminal` failed on the unrelated `waiting` row: exit 1 (`incomplete hc terminal list`) instead of exit 0. The duplicate-address test reproduced the same failure for a duplicate unrelated address. The malformed-row check passed before and after the fix.
- Green: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p 'test_go_state.py'` ran 80 tests, `OK`. `nice -n 19 python3 skills/dispatch/scripts/test_harness_question.py` ran one test, `OK`.
- `docket check` returned `valid: true` and no errors, with warnings on other tickets. `git diff 3c420155bb5c0dc6fca9ad0fd70e68fa2751f15f...HEAD --check` passed. The worktree was clean after the final gates.

## Review findings

Reviewed against `3c420155bb5c0dc6fca9ad0fd70e68fa2751f15f`, with the review round isolated against `34a59e2`.

- **Standards: Ready.** The listing shape check precedes the candidate filter. Status and uniqueness checks stay together at the Herdr boundary. No open findings. Declined: refactoring the legacy board path.
- **Spec: Ready.** The unrelated `waiting` row preserves the expected wake, while `waiting` on the recorded address exits 1 with no board. The remote check and original no-Go case still pass. No open findings. Declined: changing wake triggers.
- **Risk: Ready.** Fixed the Important finding: one unrelated terminal can no longer suppress every coordinator’s wake through an unrecognized status or duplicate address. CLI tests prove this while keeping candidate errors and malformed-list errors fail closed (level 4). No open findings. Declined: reproducing a future status in the running Herdr client; the new cases use the CLI fixture. The authenticated live run from round 1 remains in `builds/sk-xr6.77/evidence/go-state-live.json`; it was not rerun for this round.

## Final gate

Passing HEAD: `c1fde770d0f492a1e689707787d7b919434a568d`. This round is commit `c1fde77`; earlier build commits are `fab7479` and `34a59e2`. Receipt: `builds/sk-xr6.77/gates.json`.

Ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.77` from the main checkout with these `--gate` arguments, in order. Each exited 0:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

```text
check_gate sk-xr6.77: ok
gates fix/sk-xr6.77-nogo-stopped: ok
```

Gate terminal `t6qp` exited 0. No test agents or previews were started. No build work remains; publication and close-out belong to the coordinator.
