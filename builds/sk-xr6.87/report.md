# Build report: sk-xr6.87

Commit: `8365e02682b23e60644c9d7f09025d87addcb914` on `fix/sk-xr6.87-stuck-credit`. Worktree is clean.

## What changed

- `skills/dispatch/scripts/launch.py`: A stuck round skips a limited newest Fable. It names the recorded model it keeps or the first unlimited fallback it picks, and uses `fix_round`. A real move to Fable uses `step_up`. When no candidate is left, it prints the existing model-limit question once and starts nothing.
- For a Pi step-up that failed at startup, `python3 "$D/launch.py" restart <ticket>` can reuse its outstanding `step_up` grant once the terminal is gone, the round HEAD still matches, and no report exists. It reuses the brief and report path, reselects an unlimited Pi model, and logs `recovery` on confirmed startup. A failed retry on that brief refuses another attempt on the stranded grant and names the terminal to inspect. `round --from` was not used for this route: the reproduced failure already owns the next brief/report pair, so `round --from` refuses before slot selection. No Docket change was needed.
- `skills/dispatch/models.md` documents the recovery command and when to use it. `skills/dispatch/scripts/test_launch.py` covers the policy and both legacy and enforced recovery grants at the CLI seam.

## Evidence

- RED: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k test_stuck_round_asks_for_fix_round_when_newest_fable_is_limited` failed with `slot granted to fix_round, not step_up`. The old command asked for `step_up` despite the Fable limit mark.
- RED: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k recovers_a_stopped_step_up` failed with `slot granted to step_up, not resume` before the recovery branch was added.
- GREEN: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k stuck -k step_up` ran 12 tests, all passing. Coverage includes all candidates limited, ordered fallback, existing Fable and Sol/Astra steps, enforced grant redemption using the original job, and refusal after a failed recovery.
- `docket check` in the main checkout returned `valid: true`, no errors, and existing ticket warnings.

## Review notes

- **Standards — Ready.** No open findings. Recovery uses the existing restart lifecycle and admission adapter; no second launch path or new Docket command. Diff limited to the three allowed files.
- **Spec — Ready.** No open findings. Kept `fix_round` for a limited-Fable fallback and retained the no-Fable refusal. Used the existing `restart` route to avoid allocating another round or pointing to a nonexistent previous report.
- **Risk — Ready.** No open findings. The CLI tests establish that restart keeps the original grant job and admission label, and that a failed retry cannot start again on the same brief with the stranded grant. The change is adjacent to the admission block but does not edit redemption, submit, or acknowledgement code. Did not run against the real Docket ticket, live Pi, or an Anthropic account; provider and slot calls were exercised through the existing fakes. No browser or preview required.

## Final gate

Herdr `t79t` (gate terminal; exited 0). No test-session terminals started. Output:

```text
check_gate sk-xr6.87: ok
gates fix/sk-xr6.87-stuck-credit: ok
```

`builds/sk-xr6.87/gates.json` in the main checkout records passing HEAD `8365e02682b23e60644c9d7f09025d87addcb914` and exit 0 for every command, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No implementation work remains. Publication and the real-ticket recovery belong to the coordinator.
