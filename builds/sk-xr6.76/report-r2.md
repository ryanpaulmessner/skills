# sk-xr6.76 round 2

## Changed

`skills/dispatch/scripts/instruct.py` now uses the same non-stop check for replay as for first completion. A prose resume from owner chat can finish the interrupted release without writing another note. `release_resumed` still requires a hold on a stop that this completion unbound and refuses release if any stop still binds.

`skills/dispatch/scripts/test_instruct.py` adds a prose resume crash-replay test. The ordinary no-op test now completes the ordinary instruction before the stop, so it still tests a replay with no eligible hold. Its round-one fixture qualified for release under the corrected rule. The other tests are unchanged.

Branch: `fix/sk-xr6.76-resume-replay`, clean. Commits: `21afc33be35a97aa0cf6c8ba74bb48cf3510d5aa` (initial replay), `a3013246bb27fed4eeef163458f23179d4d06ad9` (prose resumes).

## Evidence

- RED on `21afc33`: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py -k prose_resume`. Replay exited zero but the assertion expected `{}` and found the original `instruction:<stop id>` hold.
- GREEN after changing replay eligibility: the same command passed. Running `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py` ran 16 tests, all OK. The prose fixture passes different evidence on replay and checks that the notes are unchanged.
- `docket check` returned `valid: true` with unrelated records warnings.

## Review findings

- **Standards — Ready.** Reviewed against `4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2`. The replay remains a table row. No new state branch, format, or dependency. Only the two allowed files changed.
- **Spec — Ready.** Fixed the Important round-one finding: replay no longer depends on `kind == 'resume'`, which requires exact text. The prose fixture reproduces the missed case. The ordinary no-op and refusal tests still pass. No open findings.
- **Risk — Ready.** Eligibility now mirrors first completion; the existing hold checks still decide whether to release. CLI tests prove replay leaves unrelated holds and holds protected by a newer stop intact (proof level 4, fake docket). No live hold was touched; no coordinator was stopped. No open findings.

## Final gates

Ran the following ordered `--gate` arguments through `closeout.py gate sk-xr6.76` from the main checkout in Herdr terminal `t6pm`. Each exited 0 at `a3013246bb27fed4eeef163458f23179d4d06ad9`:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.76: ok
gates fix/sk-xr6.76-resume-replay: ok
```

Receipt: `builds/sk-xr6.76/gates.json` in the main checkout; local tracking base `39dc0b603908d6f430acaf01ca3c07a1bbfe7df6`.

No implementation work remains. No preview or test-agent terminals were started. `t6pm` finished and is available for coordinator cleanup. Publication and ticket close-out remain with the coordinator.
