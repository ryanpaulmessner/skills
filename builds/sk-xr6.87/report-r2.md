# Build report: sk-xr6.87, round 2

Passing HEAD: `ca831bf7f3afe66b241c005131e9dfa57dc4144c` on `fix/sk-xr6.87-stuck-credit`, atop `8365e02682b23e60644c9d7f09025d87addcb914`. Worktree clean.

## What changed

`launch.py restart <ticket>` can now reuse an outstanding `step_up` grant when the stopped Pi round has no report, its HEAD is unchanged, and its recorded round model is marked limited. It no longer requires `Check launch` evidence in that case. This covers the `docket-1ph.4` loop, where Pi reported `working` at turn 0 before the provider refused its first call. Recovery still reuses the brief, selects an unlimited Pi model, records `recovery` after confirmed startup, and refuses to retry the same brief again on the stranded grant. Updated the recovery line in `skills/dispatch/models.md`.

## Evidence

- RED on `8365e02`: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k confirmed_startup`. The credit-marked fixture failed with `slot granted to step_up, not resume`; the unmarked fixture correctly refused.
- GREEN: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_launch -k confirmed_startup -k stuck -k step_up` ran 14 tests, all passing. The marked fixture confirms Pi startup at turn 0 without `Check launch`, closes the terminal, and verifies that `restart` redeems the original `step_up` grant, starts on Sol instead of the Fable recorded in `Switch model`, and logs recovery. The same fixture without the mark does not mutate the loop, redeem the grant, or launch.
- `docket check` in the main checkout returned `valid: true`, no errors, and existing ticket warnings.

## Review notes

- **Standards — Ready.** No open findings. Reuses the active model already resolved by the loop parser and the existing restart eligibility guard. Changes stay in the three allowed files.
- **Spec — Ready.** Fixed the Important finding: an active limit mark now suffices even after Pi confirmed startup. The unmarked case still refuses without startup-failure evidence. The original one-attempt guard is unchanged.
- **Risk — Ready.** The CLI tests verify the same enforced admission still redeems under its original job and the negative path leaves the record and slot alone. Round 2 does not touch redemption code. The real Docket loop was read only; no live recovery or provider launch was run. No preview required.

## Final gate

Herdr `t79v` exited 0 (`check_gate sk-xr6.87: ok`; `gates fix/sk-xr6.87-stuck-credit: ok`). No test-session terminals started. The main checkout's `builds/sk-xr6.87/gates.json` pins `ca831bf7f3afe66b241c005131e9dfa57dc4144c` and records exit 0 for these commands, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No implementation work remains. Publication and recovery of the held real ticket remain with the coordinator.
