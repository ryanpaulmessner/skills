## Changed

Merged local `main` at `6538341aac230397d1986f8af09e4bffe7465e00` into `fix/sk-xr6.35-spec-epic-retire`. Passing and clean HEAD: `a6b206bb48f3688758ce75e087fdcddb77f64315` (first parent `fa03cd4137d62eef28ffe1c8dbb74cfe8cef4131`). No PR, push or merge to main.

Resolved `skills/dispatch/scripts/closeout.py` and `skills/dispatch/closeout.md` by retaining main's abandon and design paths, then adding the spec preflight exemption, final evidence text and status message. `--spec-epic` remains a separate choice in the retirement reason group. Against the merged main, the diff touches only those two files and `skills/dispatch/scripts/test_closeout.py`; the test diff has 80 added lines and no deletions. Neither side's tests were dropped or changed to resolve the merge. No code from the open sibling PRs was taken.

The explicit flag remains necessary because the scratch Docket probe confirmed that `show --json` identifies the epic and `ls --json` identifies its children by `parent`, but neither establishes which build produced their spec. The coordinator supplies that fact. The old hold still refuses the epic. The new mode uses the existing merge and branch-deletion checks, removes the build artifacts, sets no hold, and logs the existing `close-out → end` edge.

## Evidence

The focused command passed all 13 selected CLI tests after resolving conflicts, including spec cleanup, the unrelated epic's hold refusal, code hold behavior, abandon and design retirement:

```sh
PYTHONPATH=skills/dispatch/scripts python3 -m unittest -v -k spec_epic -k infer_spec -k retire_keep_abandon -k design_round_retire -k retire_keep_logs test_closeout.FactoryStageTest
```

`git diff --check` against the merged main passed. The commit hook's Docket check reported valid with no errors; it printed existing ticket warnings. `git status --porcelain=v1 --branch` after the gates printed only the branch header.

All seven gates ran once on `a6b206bb48f3688758ce75e087fdcddb77f64315` from Herdr terminal `t644` using `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.35` in the main checkout. The exact `--gate` arguments, in order, were:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

The terminal exited 0 and `builds/sk-xr6.35/gates.json` records exit 0 for each command at the merged HEAD. Final output:

```text
check_gate sk-xr6.35: ok
gates fix/sk-xr6.35-spec-epic-retire: ok
```

## Review findings

- **Standards — Ready.** No findings. Against the brief base, the integration brings in main wholesale; against the merged main, only the spec variant and its docs/tests differ. Main's retirement effect order, abandon result, design archive/stage handling and scores remain intact.
- **Spec — Ready.** No findings or contradictory tests. The real-git CLI fixture still proves merged spec cleanup and the allowed final stage. Nothing changes for an unrelated epic unless the coordinator explicitly selects spec mode. No graph edit was needed.
- **Risk — Ready.** No findings. Proof level 4: the CLI tests check the epic outcome and artifact deletion with real git and fake docket/hc/gh, and the full suites pass on both Python versions. Typed owner notices, supervised gates, checkout locking and publication's handling of base moves are unchanged relative to merged main. No live epic or PR was retired for verification.

No remaining build work. Publication and removal of finished gate terminal `t644` are left to the coordinator. No test-agent terminals were started.
