# sk-xr6.51 build report

## What changed

`factory/factory.yaml` now schedules `start_pr_writer` after `log_publish` when a `presented` result takes the runner from `trying` to `writing_pr`. `docs/specs/factory-runner.md` uses the same wording as row 18. Row 18 did not change.

### Exact handoff to Foreman

| Row | Transition (unchanged) | YAML effects before | YAML effects after | Spec effects before → after |
| --- | --- | --- | --- | --- |
| 22 | `trying`, `presented`, agent, no guard → `writing_pr` | `[log_publish]` | `[log_publish, start_pr_writer]` | `log publish` → `log publish; start writer` |
| 31 | `merging`, `merge_verified`, runner, `clear` → `closing` | `[sync_main, install]` | `[sync_main, install]` | `sync-main.py`; `closeout.py install` → `sync-main.py`; `closeout.py install` (the runner starts the close-out evidence writer on success) |

Row 31 adds this YAML comment to `install`: `The runner starts the close-out evidence writer after closeout.py install succeeds.` This keeps the table aligned with the other rows: effect names represent calls the runner schedules, not nested operations. Foreman's `lib/foreman/runner/drive.ex:400` already starts the writer in the `install` adapter's success branch. A separate effect would schedule the start twice unless Foreman also changed that adapter. `closeout.py install` itself is unchanged.

`scripts/check_factory.py` rejects any explicit row targeting `writing_pr` without `start_pr_writer`. A general worker-start check needs a state-to-effect contract the YAML does not carry. The worker list names worker roles, not which state requires which effect; `install`, for example, already starts a writer without a `start_*` effect. No new vocabulary was added.

## Evidence

- RED: `python3 -m unittest discover -s scripts -p test_check_factory.py -k every_row_entering_writing_pr` failed for `source='trying', event='presented'`: `'start_pr_writer' not found in ['log_publish']`. The same command passed after the row edit.
- RED: `python3 -m unittest discover -s scripts -p test_check_factory.py -k rejects_pr_writing` failed before the checker edit: exit 0 instead of 1 for a fixture lacking `start_pr_writer`. The fixture now verifies exit 1 and the row-specific diagnostic.
- On the merged tree, `python3 -m unittest discover -s scripts -p test_check_factory.py` passed all 39 tests; `python3 scripts/check_factory.py` reported `factory: 11 stages, 9 workers, 0 errors`.
- The shipped YAML parser confirmed that the full parsed manifest matches the new base except for the appended effect on `trying/presented`. All three `writing_pr` rows list `start_pr_writer` exactly once. Row 31's parsed value is unchanged.
- `git diff --check` passed. Offline `docket check` returned `valid: true`, with no errors and unrelated ticket warnings.

## Review findings

- **Standards — Ready.** No findings. The effect stays in the state table; the checker uses the existing row/effect validation. No worker or dispatch code changed. The merge preserved the upstream owner-stop test and both new PR writer tests.
- **Spec — Ready.** No findings. Row 22 matches row 18; row 31 documents the existing adapter without adding an effect. The diff against the updated main touches only the four allowed files. A real Foreman run is outside this build's scope.
- **Risk — Ready for pin adoption.** No critical or important findings. Parser proof (level 4) shows that only row 22 changes behavior and that it cannot schedule two writer starts from its effect list. Foreman must adopt the new pin to use the row. The live adapter sequence, including stale try-it rejection and the writer receipt, was not rerun here. The cheapest downstream check is to rerun the Foreman scratch `presented` case against the new pin and assert `log_publish` then one writer start.

## Remaining work

Foreman owns pin adoption and the downstream runner check. No workers, browser sessions, or live publication were started. Gate terminals retained for coordinator removal: `t5qx` (original head) and `t5rn` (merged head).

## Commits and final gates

- Implementation: `920bc8810d0790a29b72d8de2d856cac1682837a`.
- Passing HEAD: `8817cd95141e9ccce562c2fff6ed352603ac4edd`, after merging local main `b70f38a729e906137362430bcf57ffdf4a0b83b3` as requested. The only conflict was adjacent test insertions in `scripts/test_check_factory.py`; both were retained.

From the main checkout, terminal `t5rn` ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.51`, with these `--gate` values in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.51: ok
gates fix/sk-xr6.51-start-writers: ok
```

`builds/sk-xr6.51/gates.json` pins the passing HEAD and records exit 0 for each command. The model gate accepts the updated main's two known stage-log findings; it does not verify writer launches.
