# sk-xr6.72 — round 2: procfs sampling race

## Changed

`skills/dispatch/scripts/test_closeout.py` now treats both `FileNotFoundError` and `ProcessLookupError` when reading `/proc/<pid>/stat` as a disappeared process. This covers the zombie sampler and the `process_running` cleanup check used by the detached-descendant test. The post-exit checks still assert that the PID entries do not exist; those checks do not open or read `/proc/<pid>/stat`.

Commit `f6d27256b6e63523b7f25a404e9f74dcc626b28b` was made on top of `5ed8e32`, preserving the existing merge. No change to `closeout.py` this round. The worktree is clean; no push or PR.

## Evidence

- **Red:** reproduced the publish failure on attempt 13 of the unmodified Python 3.9 focused loop. The traceback reached `Path.read_text()`'s `f.read()` and raised `ProcessLookupError: [Errno 3] No such process`.
- **Green:** from `skills/dispatch/scripts`, ran `nice -n 19 python3 -m unittest -q test_closeout.CloseoutTest.test_gate_reaps_adopted_zombies_while_running` 20 times and `nice -n 19 uv run --python 3.9 --no-project python -m unittest -q test_closeout.CloseoutTest.test_gate_reaps_adopted_zombies_while_running` 20 times. Both were **20/20**. Python 3.14 observed 0–4 zombies; Python 3.9 observed 0 in all 20 runs. All assertions, including no orphan PID remaining after exit, held.
- The detached-descendant test and four existing timeout, parent-death, and lock tests also passed in a focused Python 3.9 run (`Ran 5 tests ... OK`). `docket check` was valid with warnings and no errors.

## Review notes

### Standards — Ready

Reviewed the round 2 delta against `5ed8e32` and checked it against the original brief base `93499b8d1dd441b7418e9c75b37b964848dd0b43`, separating inherited main and publication changes. Only two exception handlers changed. They handle the two disappearance errors specifically, without hiding unrelated I/O or parse failures. No open findings.

### Spec — Ready

Fixed the process-disappearance race at both test read sites. Zombie threshold, gate return-code assertions, and post-exit absence checks are unchanged. No open findings. macOS runtime was not tested; this repair affects Linux test observations, not supervisor code.

### Risk — Ready

The supervisor reaping a PID during the observer's read is not a test failure. The exact failure reproduced on the old code and the corrected sampler passed the repeated real-shell cases on both Pythons (proof level 4). No remaining Critical or Important findings.

## Final gate

Herdr terminal `t6jy` ran `closeout.py gate sk-xr6.72` from the main checkout and exited 0:

```text
check_gate sk-xr6.72: ok
gates fix/sk-xr6.72-gate-reaper: ok
```

`builds/sk-xr6.72/gates.json` records the following commands in order, each exit 0, at `f6d27256b6e63523b7f25a404e9f74dcc626b28b` (base `4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2`):

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No brief work remains. No fresh test-agent terminals were started. No UI or preview checks apply.
