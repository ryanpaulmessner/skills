# sk-xr6.42 — Record build approval by PR URL

## What changed

`skills/dispatch/scripts/closeout.py approved --pull <url>` resolves the PR's head branch against recorded build loops. For a match, it takes the ticket form's approval path: verify that the selected build PR is the requested URL, check its gates at the pinned head, log `merge-approval -> integrate` with `URL at head`, and save any typed verdict for retire. I chose shared routing over refusal because it needs no change to `require_approval`, the merge guard, or the receipt format. A pull without a build can still use `--pull` without a gate receipt. `skills/dispatch/closeout.md` step 6 explains both forms.

## Evidence

- RED: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.FactoryStageTest.test_approved_pull_logs_the_pinned_integrate_row` failed with `('publish', 'merge-approval', 'allowed') != ('merge-approval', 'integrate', 'allowed')`. The pinned command printed, but the stage never advanced.
- GREEN: Five focused CLI cases passed (`Ran 5 tests ... OK`): pinned row with exact evidence and no duplicate across forms, typed receipt, refusal to substitute a different PR from the branch listing, missing-gates refusal in both forms, and unchanged owner-approved and records-only behavior with no loop or gates file. Tests use real Git with fake `gh` and docket.
- Both known base failures passed in the complete suites after incorporating the coordinator's updated local main, which contains sk-xr6.43. No exclusions.

## Review findings

- **Standards — Ready.** No Critical or Important findings. The change reuses the existing branch resolver and factory transition instead of adding an approval writer. No new format, stage, or dependency. `git diff --check` was clean against the original base for the slice and against the updated base for final HEAD.
- **Spec — Ready.** The URL and ticket forms reach the same evidence and typed receipt for recorded builds. Unrecorded pulls and the `queue` and `hand-over` paths preserve their behavior. `require_approval`, the merge guard, docket and `launch.py` are outside the diff.
- **Risk — Ready.** The load-bearing fact is that URL discovery cannot substitute a different PR or skip gates for a matched build. CLI proof (level 4): `test_approved_pull_does_not_substitute_a_different_pr_for_the_branch` refuses without printing a merge or advancing the stage; `test_approved_requires_current_gates` requires the same receipt for both forms. The merge-approval and factory-stage checks and mutants all exited zero. The checkers' documented sync pins predate other docket/dispatch changes; a broad resync is separate work, not asserted here.

## Commits and final gates

- Slice: `e2f24aa532487852a2b0b617f31f96407af3807d`.
- First local base merge: `10fda7e41ec10432a2df761c691f4cce9115518c`; all nine gates passed (terminal `t5cy`).
- Final tested HEAD: `8bc21248b6b95e02b959848d201fda2ab1167aa8`, including local main `b426f015abe49083306933db61db752e7bdabdab`. Clean worktree. No push or PR.

From `~/dev/utils/skills`, terminal `t5dp` ran:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.42 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/mutants.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

Exit 0; `builds/sk-xr6.42/gates.json` names final HEAD and records nine zero exit codes. Final terminal output:

```text
check_gate sk-xr6.42: ok
gates fix/sk-xr6.42-approved-pull-row: ok
```

No implementation work remains. No live PR or browser checks; the brief calls for the CLI fixture. No child agents started. Terminals `t5cm` (pre-commit checks), `t5cy`, and `t5dp` have exited.
