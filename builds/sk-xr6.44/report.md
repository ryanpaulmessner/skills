# sk-xr6.44 — Claim granted build tickets at launch

## What changed

- `skills/dispatch/scripts/launch.py`: `go --self` reads the status of the primary ticket and each `--also` ticket directly. It claims tickets not already `in_progress`, including siblings absent from `ready --go`.
- The delegated `start` test reproduced the same gap after confirmation. The existing claim loop now includes `granted` and `waiting_for_slot` rows from its pre-launch snapshot and skips rows already `in_progress`. Slot admission, confirmation and sibling holds are unchanged.
- `skills/dispatch/scripts/test_launch.py`: CLI tests cover both cases, repeated claims, sibling selection and slot release on a failed self claim.

## Evidence

- RED: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_go_self_claims_a_granted_ticket` failed with `Lists differ: [] != [['docket', 'update', 'demo-1', '--status', 'in_progress']]`.
- RED: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_first_launch_claims_granted_and_slot_waiting_tickets_after_confirmation` recorded `hc get t9 --json` but neither expected `docket update`.
- GREEN: the ten focused claim, startup and slot-release CLI tests passed (`Ran 10 tests in 5.814s`, `OK`). The final gates below include all of them. `docket check` in the main checkout returned `valid: true`, no errors, and existing ticket publication warnings.

## Review findings

- **Standards — Ready.** No findings. The two claim sites remain separate because they have different admission and timing rules. No new lifecycle, dependencies or configuration.
- **Spec — Ready.** No findings. Self builds use status for all build tickets; delegated startup changed only after its CLI test went red. Pickup and stalled rules were not modified.
- **Risk — Ready.** No findings. The fake-docket CLI tests show self claims skip tickets already in progress and release the slot on update failure. The delegated test shows the claims happen after startup confirmation and skip an already-in-progress sibling. This is CLI-level evidence (level 4), not a live Docket run. Real ticket claims and browser behavior were not exercised.

## Final gates

Implementation commit: `e526f17760aefd11df8cf015339a1e8d85e7fc02`. At the coordinator’s direction I merged local `main` (`2ba46a23dd4509f22770ec01a303281c872fe6dd`). Passing HEAD: `57ae6e1ca0e8f0561e43e6b4119c948b7e30616f`.

Ran `closeout.py gate sk-xr6.44` from the main checkout with the following `--gate` arguments in order. Each exited 0 at the passing HEAD, as recorded in `builds/sk-xr6.44/gates.json`:

```text
python3 scripts/check.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Final terminal `t5cx`, exit 0:

```text
check_gate sk-xr6.44: ok
gates fix/sk-xr6.44-self-claim: ok
```

The first gate terminal, `t5cn`, exited 1 on the previous base with only the two known failures (`builds/sk-xr6.44/gate-fail-1.log`):

```text
FAIL: test_go_after_pick_names_the_retire_command_then_launches (test_closeout.CloseoutTest.test_go_after_pick_names_the_retire_command_then_launches)
FAIL: test_retire_keeps_a_live_answered_design_round (test_closeout.CloseoutTest.test_retire_keeps_a_live_answered_design_round)
```

Both gate terminals have exited; no test-agent terminals were started. No implementation work remains. Publication is with the coordinator.
