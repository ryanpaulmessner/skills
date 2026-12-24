# sk-cez round 3 — merge local main

Merged local `main` at `db165e140dea7e5c70ac310bcccfe84dcb186aaa`. Merge commit: `63e70c6421cbbdec57b6066c7a4516e35c78e205`. Follow-up test commit and passing HEAD: `f11dede9be1fe106a1051e645488e3922e56d586`. Worktree clean; no fetch, push, or later tip merge.

## Conflict resolutions

- `skills/dispatch/scripts/launch.py`: kept `shell_path` and `brief_paths` with main’s `prepare(args, project, *, after_pick_granted=False)`.
- `skills/dispatch/scripts/test_go_state.py`: kept `home_paths` alongside main’s `capacity`, `read_grants`, and `report_time`. The fixture persists the selected report path form and still sets the actual report’s mtime when requested.
- `skills/dispatch/scripts/test_launch.py`: kept exact `~/` expectations and updated the new-build fixture assertions to main’s `demo-1-build` after observing three failures. The legacy-name fixture remains unchanged.

## Path audit and review

- **Standards:** No open findings in the merge diff. `git diff --check` against the merged main tip passed. Main-checkout `docket check` reported `valid: true` with existing warnings.
- **Spec:** `prepare --from` (sk-xr6.52) uses the same formatted brief and loop writers as ordinary prepare. Design fix rounds (sk-xr6.53) share the existing brief and evidence path formatting. Abandon-retire (sk-xr6.46) reads via `loop_record.read` and does not add a worktree, repo or report path field. Gate and review check evidence already use repo-relative paths.
- **Risk:** New `Runner:` writes shorten only `result.path` and string entries in `agent.inputs`. A fake-HOME test failed before the change and passed afterward, along with the round-trip tests. Existing `Runner:` history is carried through byte-for-byte at prepare. Paths outside HOME and other fields are unchanged. Main’s tip-merge failure can still copy an absolute failed-gate log path into free-text findings; I left that existing behavior unchanged as requested. The check and scrubs are untouched.

Thirteen focused checks passed. The first full dispatch run found two tip-merge tests sharing a stale absolute `Report:` assertion. Both passed after switching that assertion to the exact `~/` form; neither test was dropped. The final full run was green.

## Final gates

`closeout.py gate` recorded all five commands in order with exit 0 at `f11dede9be1fe106a1051e645488e3922e56d586`, against `db165e140dea7e5c70ac310bcccfe84dcb186aaa`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
3. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
4. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

Output: `check_gate sk-cez: ok`, `gates fix/sk-cez-home-paths: ok`. Receipt: `builds/sk-cez/gates.json`. Command terminals `t5w7` and `t5wb` both exited. No test agents launched. No remaining build work; publication stays with the coordinator.
