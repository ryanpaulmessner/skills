# sk-f6d report, round 2: template line out, main merged, factory note, module timeout

Status: complete. Final HEAD `ef56b42` on `perf/sk-f6d-gate-time` (worktree `~/dev/utils/f6d-gate-time`). Not pushed, no PR, no merge. Not user-facing: no `## Try it`.

## Summary

Round 1 is in place (`81b9e0b` runner, `e375aef` docs). This round:

1. **Template line removed** (`33d0b88`): `skills/dispatch/brief-template.md` is back to its base content.
2. **`main` merged** (`2789fbd`): `main` had moved to `2369424`, including PR 209 (`.factory/imports/house.yaml`, `repo_factory.py`). Clean merge, no conflicts.
3. **Factory note updated** (`12e2143`): the `build` note in `.factory/imports/house.yaml` now names `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts` and `-s scripts`, then the same two under `uv run --python 3.9 --no-project python`. `repo_factory.py --require` and `scripts/check.py` both pass.
4. **Per-module timeout** (`ef56b42`): `run_tests.py --timeout SECONDS`, default `DEFAULT_TIMEOUT = 1800`. A module still running at the timeout has its whole process group killed (`start_new_session` plus `killpg`), and the run fails with `<module>: timed out after <N>s` and `FAILED: <module>`. Non-positive values exit 2.

## Changes in detail

- `skills/dispatch/scripts/run_tests.py`:
  - `run_module` now uses `Popen` with `start_new_session=True` and `communicate(timeout=...)`. On timeout it SIGKILLs the group and returns exit code `None`.
  - The failure filter is `code != 0`. This matters: `None` is falsy, so `if code` would have silently passed a timed-out module.
  - The `--timeout` flag is a float, validated as `> 0`.
- `skills/dispatch/scripts/test_run_tests.py`: 3 new tests, written red first (the `DEFAULT_TIMEOUT` attribute and the flag were missing; the failures were the expected `AttributeError` and exit 2):
  - `test_hung_module_fails_by_name_at_the_timeout`: a module that sleeps 60 s and starts a `sleep 60` grandchild. The run must end in under 30 s, exit 1, name the module, and report `timed out after 2s`. The grandchild holds the output pipe, so the under-30-second check also verifies the group kill.
  - `test_default_timeout_is_generous_enough_for_test_closeout`: `DEFAULT_TIMEOUT == 1800`.
  - `test_timeout_must_be_positive`: `--timeout 0` exits 2.
- `.factory/imports/house.yaml`: the build note only. No other factory keys changed.
- `skills/dispatch/brief-template.md`: the line I added in round 1 is removed. The file matches its base content.

## Evidence

### Gates at `ef56b42`

Recorded with `closeout.py gate sk-f6d` from `~/dev/utils/skills`, in this order. All exit 0. `builds/sk-f6d/gates.json` tip is `ef56b4267cfd537a75a8058bed60878d01b40258`.

```
python3 .claude/skills/verify-factory-stage-log/check.py   -> exit 0
python3 scripts/check.py                                   -> exit 0 (68 skills, 0 errors)
python3 skills/dispatch/scripts/repo_factory.py --require  -> exit 0
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts          -> exit 0, 214.1 s
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts -> exit 0, 203.4 s
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts     -> exit 0, 0.3 s
```

Output: `check_gate sk-f6d: ok`, `gates perf/sk-f6d-gate-time: ok`.

Test counts, from the loader without running them: `skills/dispatch/scripts` has 708 tests (689 in round 1, plus 3 timeout tests, plus the `test_repo_factory`/`test_launch` tests that came with the merge). `scripts/` has 23. The suites ran green in the recorded gates, so the counts are not in any gate log. Round 1's 689 was measured before the merge.

Load: 1-minute average 8.23 at the end of the gate run and 6.62 at the next check.

### Timing

The round-1 before/after table (median 889.7 s → 402.8 s on `e375aef`) still stands for that tree. This round's runner is measured once here, 214 s on the system suite and 203 s on 3.9, on the merged tree with the extra tests. I did not re-run the discover baseline on the merged tree.

### Timeout behavior

Verified by the test above (red, then green: `Ran 10 tests ... OK`). The default is far above any real module: `test_closeout` takes about 226 s serial, so under four jobs and load it stays well inside 1800 s.

## Review notes

Diff since `e375aef` (this round's commits only), with the merge excluded: Standards, Spec, and Risk for process handling and shared config.

- **Standards:** Stdlib only, Python 3.9 compatible (the 3.9 suite ran green), same style as the rest of `skills/dispatch/scripts`. The `code != 0` filter is deliberate; see above. No fixes needed.
- **Spec:** Met. Both coordinator fixes are done, with the timeout added and the gates re-recorded at the new HEAD.
- **Risk, checked:**
  - The timeout kills the module's process group with SIGKILL and no grace. Tests get no chance to clean up. A timed-out run is a failed gate, so this is acceptable.
  - A grandchild that calls `setsid` leaves the group, so `killpg` misses it, and it can hold the output pipe open. `communicate()` would then wait for it. This is not covered by the test. Left open: it needs a test module that escapes its session, and the house tests do not do that.
  - The merge brought in `scripts/` tests (`test_check`, `test_check_factory`, `test_sync`, `test_python39`) and `evals/code-review` tests. The `evals/` folder is not in any Done-when gate, so I did not run it. Its tests are not part of this brief's gate list.
- **Process:** Round 2 timeout tests were written red first, as the round-1 note asked.

## Remaining work

None in scope. Ticket `sk-f6d` stays `in_progress`; the coordinator closes it.

Discovered, not created as tickets (per brief):
- `evals/code-review` tests are not in any gate. Worth a ticket if they should be.
- Escaped-grandchild handling for the timeout (above).

## Commits

- `33d0b88` docs: drop skills suite line from the shared brief template
- `2789fbd` chore(sk-f6d): merge main into perf/sk-f6d-gate-time
- `12e2143` chore: name run_tests.py in the skills build gate note
- `ef56b42` dispatch: per-module timeout in run_tests.py

Earlier, from round 1: `81b9e0b`, `e375aef`.

## Cleanup

No Herdr terminals or child sessions started. Nothing to `hc kill`.
