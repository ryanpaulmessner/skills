# sk-xr6.54 — Interrupted approval attempts

## Changed

`closeout.py approved` now syncs a `- Approval attempt: ` line to the build’s existing `loop.md` before the approval lookup. The line names the pull URL and full head SHA. Both the ticket form and `--pull` for a recorded build stop without printing a merge if an attempt is unresolved, including when the PR has since been reported merged. Unrecorded pulls, `require_approval`, the merge guard and the successful output are unchanged.

A later allowed `merge-approval → integrate` row with evidence `<pull> at <head>` supersedes the attempt. An older row, even for the same pin, does not. A returned refusal from the read-only approval lookup clears the attempt, as does a successful check that does not need a new stage row. The factory runner spec and x-runner annotations map an unresolved attempt to row 35 (`result unknown`).

**Recovery:** Confirm no `approved` process is still running. Inspect the named PR and head in GitHub, docket and `loop.md`. If docket advanced and the row is missing, reconcile the stage log before retrying. If it is safe to recheck and the attempt has no receipt, append `- Approval attempt: {"pull":"<url>","head":"<sha>","status":"cleared"}` with the exact recorded pin. Run `approved` again for a fresh check; the clear line is not approval. This is documented in dispatch close-out step 6.

## Evidence

- **Red:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_approved_stops_on_an_interrupted_attempt_without_an_integrate_row` failed on the original code with `[] != [(pull, head)]` after real `SIGKILL` and before the integrate row.
- **Green:** The CLI test now finds the exact pin, verifies that both entry points refuse and print no merge, and verifies that a later matching integrate row resolves the marker without a duplicate row. Another CLI test kills a recheck during the docket lookup and proves that the previous integrate row does not resolve it. The returned-refusal test proves that a normal missing approval can be retried; the existing successful-rerun tests show there is no stale marker. All use real Git and fake GitHub/docket.
- `docket check` in the main checkout returned `valid: true`, no errors, with unrelated existing warnings.

## Review

- **Standards:** No open findings. Foundational Thinking kept the record in `loop.md` under its existing lock; no new store or stage. The merge-approval verifier’s fixture supplies the loop file without changing its assertions. Declined to judge unrelated close-out procedures.
- **Spec:** No open findings. The marker precedes the lookup, both recorded-build entry points stop on interruption, and the stable successful merge output and pin checks are unchanged. Declined to judge Foreman’s separate consumer implementation.
- **Risk:** No open findings in this diff. The load-bearing fact is ordering: only a later receipt at the same pin resolves the marker. Proof level 4: the CLI SIGKILL tests exercise this with both a half-written stage and an older same-pin receipt. The model verifiers still check stage transitions and the pinned merge contract; they do not replace the crash tests. No live GitHub merge or Foreman deployment was attempted.

## Final gates

Feature commit `42a50cb`, local base sync `98af007`, final tested HEAD `a0c034c8c4d1ce3f366044dfe63d94618e410a4e` (base `1183462`). Worktree clean. Per coordinator direction, later main tip `db165e1` was left for publish to merge and re-gate.

Ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.54` from the main checkout in Herdr `t5vw`, with one `--gate` for each command below in order:

```text
python3 scripts/check.py
python3 .claude/skills/verify-merge-approval/check.py
python3 .claude/skills/verify-merge-approval/mutants.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

The terminal exited 0 and printed:

```text
check_gate sk-xr6.54: ok
gates fix/sk-xr6.54-approved-attempt-marker: ok
```

`builds/sk-xr6.54/gates.json` records all nine exits as 0 at the final HEAD. Precommit terminal `t5sj` and the first all-green gate terminal `t5t6` also exited 0. No interactive test sessions or previews were started.

No remaining implementation work in this slice. Publication and Foreman’s restart consumer are outside the build.
