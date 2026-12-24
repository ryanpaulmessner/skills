# sk-xr6.65: Typed owner abandonment for row 34

Commit and passing HEAD: `34f536ebf6438ff43adf4e4d0f8355e1ed10ddd5` on `feat/sk-xr6.65-typed-abandon`. Reviewed against `e42337c66f632a4dec4662e065c60e4c79591c57`. The worktree is clean. Nothing pushed or merged.

## What changed

- `go-state.py` lists matching accepted Docket abandonments under `pending_abandons`. They make the board `work` and follow coordinator scope. A replaced or restarted build cannot inherit an earlier acceptance. An unreadable list fails the board read; only an older Docket's unknown `instruction` command counts as an empty list.
- `instruct.py abandon-outcome` re-reads the ticket's typed records and checks the question ID, current brief and effective terminal, pending state, and exact acceptance before calling Docket's outcome command. It writes no legacy note. Stop, resume, ordinary instructions and retirement code are unchanged.
- Factory row 34 names the typed source and current-build guard. The runner spec and Go queue runbook describe rechecking before acting, logging `end`, retiring, verifying retirement, then recording the outcome.

## Evidence

- Red: `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_pending_abandon_of_current_build_makes_board_work` returned an empty board with exit 4 instead of 0. The same command passed after wiring the typed read.
- Focused green: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_go_state test_instruct test_harness_question`: 109 tests, OK. Covers old brief, old and effective restart terminals, stale and handled rows, ordinary confirmation and note text, malformed or failed list, legacy command absence, coordinator scope, and outcome success and refusal.
- Installed Docket in the main checkout: `docket instruction list --json` returned `[]`; `instruct.pending_abandons()` from the build also returned `[]` against that checkout. Full live `go-state.py` returned `Open pull request list unavailable or incomplete.` on both main and this branch. No real abandonment was filed, accepted or retired.
- `docket check` in the main checkout returned `valid: true`, no errors, and existing ticket warnings. `git diff --check` was clean.

## Review notes

- **Standards: ready.** Typed JSON is validated at the Docket boundary. The factory table declares the guard; the Docket state machine still owns the one-time outcome. Updated the existing CLI fakes to reflect the extra read, with no unrelated production changes. No open findings.
- **Spec: ready.** Fixed the test fixture for the empty-board negative case so it reaches the question read rather than failing on a missing Herdr stub. Checked the ticket and brief against both board paths, the separate outcome command and the runbook. No open findings. Owner filing and the retirement implementation were out of scope.
- **Risk: ready (proof level 4).** The safety fact is that neither note text nor an accepted but different or no-longer-pending instruction can submit an outcome. The fake-Docket CLI tests verify refusal before the outcome call and a persisted handled row on success. The installed Docket read check covers the empty live response, not a live retirement. The stage-log check covers the existing wildcard edge, not the runner's eventual locked execution of the effects.

## Final gates

`closeout.py gate` ran from the main checkout in Herdr terminal `t746`, on the build worktree. The receipt at `builds/sk-xr6.65/gates.json` pins the passing HEAD above. All seven commands exited 0, in order:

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
check_gate sk-xr6.65: ok
gates feat/sk-xr6.65-typed-abandon: ok
```

The stage check reported 909 no-fault and 3,404 one-fault states with no rule breaks. Mutants caught all 24 injected breaks. No test sessions or preview were started. No implementation work remains in this brief. Live retirement was not exercised.
