# sk-xr6.15 runner records

Commit `a06126ed4080c7f2343e4d87d83b7debc36c1e61` on `feat/sk-xr6.15-runner-lines`. The worktree is clean.

## What changed

- `skills/dispatch/scripts/loop_record.py runner TICKET KIND 'JSON_OBJECT'` appends one `- Runner:` line with a UTC `at` and the decision 23 fields for `watch`, `agent`, or `result`. The command rejects unknown kinds, missing or extra fields, and invalid top-level field types before writing.
- `parse_runner_log` reads those records in file order. `parse_stage_log` and `current_stage` are unchanged. Runner and stage writes take the same nonblocking loop lock; Runner writes do not read or update the docket stage.
- `tally` counts watch agreements and disagreements and retains the rows with no match under `watch.no_row`, with their ticket IDs. The CLI prints the counts. With no watch records, both the tally data and CLI output retain their earlier shape.

## Evidence

The watch CLI test failed with `0 != 1` on an empty append; the agent and result tests failed with `unknown runner kind` before those schemas were added. The tally test failed because it had no watch count. `python3 -m unittest discover -s skills/dispatch/scripts -p test_loop_record.py` then passed 57 tests. The lock test holds an exclusive lock from the test process and confirms that the CLI refuses and leaves the record unchanged. `docket check` found no errors and reported an unrelated `sk-i4k` bookkeeping warning.

## Review findings

- **Standards:** Ready. No findings. The schema is declared as data, and the common lock does not combine Runner records with stage movement policy.
- **Spec:** Ready. No findings. The sk-cez home-path helper was not available, so `result.path` and `agent.inputs` are stored as given, as the brief permits. Callers can pass `~/…` paths. The foreman consumer was outside this build and was not exercised.
- **Risk:** Ready. No Critical or Important findings. The safety fact is that a Runner append preserves the stage record and shares its file lock. The focused CLI run passed all eight Runner-named tests, including contention and stage isolation (proof level 4). Expect small integration conflicts with sk-zss.3 and sk-cez in `loop_record.py`.

No remaining work in this slice. No preview or fresh test sessions were required. Herdr gate terminal `t3qg` exited 0.

## Final gates

`closeout.py gate sk-xr6.15` ran from the main checkout and recorded these commands, in order, at HEAD `a06126ed4080c7f2343e4d87d83b7debc36c1e61`:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

All four exits were 0 in `builds/sk-xr6.15/gates.json`. Terminal output:

```text
check_gate sk-xr6.15: ok
gates feat/sk-xr6.15-runner-lines: ok
```
