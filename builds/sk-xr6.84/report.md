# sk-xr6.84 — Passing gate timings

## What changed

`skills/dispatch/scripts/closeout.py` stores a `timing` list for each passing command in `gates.json`. It keeps only lines starting with `gate: `, in capture order within each stream (stdout first, then stderr). Commands without matching lines store `[]`. The shared writer covers `gate`, `publish`, and `regate`; reusing a pass preserves the list. Failure logs and gate matching are unchanged. `skills/dispatch/closeout.md` documents the field.

Commit and passing HEAD: `2b578d46f8d148a41963a18c20fb920dba3053bf`. Worktree clean. No push, PR, merge, or ticket status change.

## Evidence

- RED → GREEN: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_records_only_timing_lines_from_successful_output`. Before the change the timing list was missing (`[]` in the assertion); afterward the test found exactly `gate: setup 2s`, `gate: build 12s`, and `gate: total 30s (including slot wait)` under the right command. The separate command without timing output remained empty.
- Five focused CLI tests passed in 8.333s: the regression, full failure logs (including non-timing text and a non-UTF-8 byte), `publish` reuse and `regate`, current gate checks in `approved`, and a changed gate plan in `queue`.
- Before commit, `python3 .claude/skills/verify-merge-approval/check.py` exited 0 (`check: no rule breaks`; 68 ExactGates cases). It accepts both passing receipt shapes and rejects a failed gate even if it has timing. `python3 .claude/skills/verify-merge-approval/mutants.py` exited 0 and caught all 28 mutations. `docket check` in the main checkout returned `valid: true` with existing ticket hygiene warnings.

## Review notes

- **Standards — Ready.** No findings. Output processing stays in the existing shared writer; no new state or capture behavior. `git diff --check b3abcea2e551ca3495e7aa9ae1171699e0a481aa...HEAD` passed. Declined: unrelated gate-runner and test-harness cleanup.
- **Spec — Ready.** No findings. CLI coverage verifies filtering, command association, quiet gates, full failure logs, pass reuse, and regating. Both approval receipt shapes are verified. Declined: docket UI and admission behavior, out of scope.
- **Risk — Ready.** No findings. The safety fact is that `timing` is just receipt data: the existing head, exit, command, and test-tree checks do not consult it. Level 4 proof: the real approval verifier passed against both shapes, and focused CLI tests exercised `approved` and the `require_gates` command-list path used by `queue`. No native docket reader for the `gates.json` contents was found in the checked source; consuming the new field in docket was not tested. Capture remains separate by stream, so the list does not imply interleaved wall-clock order.

## Final gates

Run from `~/dev/utils/skills` in Herdr `t736`, with the tests running in the build worktree:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.84 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

```text
check_gate sk-xr6.84: ok
gates feat/sk-xr6.84-gate-timing: ok
```

Exit 0; `builds/sk-xr6.84/gates.json` lists eight exit-0 checks at the passing HEAD. That receipt was written by the main-checkout runner and uses the old shape; the new shape was verified through the worktree's CLI tests.

## Remaining work

None in this build. The coordinator owns publication and any needed integration with sibling changes. No interactive test sessions or browser previews were started. Finished Herdr command terminals: `t730` (precommit checks), `t736` (final gates).
