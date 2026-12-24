# sk-xr6.74 build report

## What changed

`skills/dispatch/scripts/launch.py` redeems the exact ranked grant before starting a terminal or sending a finishing turn. The launch ID controls the receipt and the `docket.launch` label; only an optional admission pin controls the checkout tip. Ranked self starts check Docket's `running` reply and its top-level ID. `launch.py send <ticket> --from <message file>` takes a `resume` grant before sending instructions to a live build. A review send uses this command or `round`, as appropriate; `review-start` still only records a stage. The Dispatch skill and slot docs point coordinators to the new command.

Commits: `8b746121272da5e603572e5261dda7c7d172ed5a` (redemption and send) and `b6d1539bff24d77fe79a747fe305022e8b5b5da6` (integration fixtures and the existing Herdr send shape). The worktree is clean. No push, PR, or merge from this build.

## Evidence

- RED: `nice -n 19 python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_plain_new_start_redeems_before_running_with_launch_label` failed on the original code: fake Herdr recorded `hc run`, but fake Docket recorded no `slot redeem`. The test passed after the fix.
- CLI tests cover a plain grant, a refused redeem, mismatched launch and self IDs, lost replies, and recovery after Docket has already observed a start. For a live resume send, they check the redeem → label → send order. A failed label returns the unused launch; a failed send leaves the reservation and blocks a retry.
- The first full gate (`t70g`) exposed an uncovered Herdr argument shape and six stale fake-Docket fixtures. The coordinator approved updating the fixture responses only. The affected tests were `test_go_after_pick_names_the_retire_command_then_launches`, `test_tip_merge_conflict_aborts_and_sends_git_output`, `test_tip_merge_failing_gate_aborts_and_sends_the_log`, `test_prototyping_fix_round_keeps_review_from_correct`, `test_retire_releases_self_slot`, and `test_retire_succeeds_when_slot_already_freed`. Those six, the six Herdr call-shape tests, and the resume-send CLI test passed together (13 tests). No `closeout.py` or gate-runner changes.
- `docket check` in the main checkout reported `valid: true` with no errors and existing ticket warnings. Installed `docket slot redeem --help` confirms top-level grant IDs and optional admission pins.

## Review notes

- **Standards:** Reviewed against `1c66e6fbb3940e5b1cd1f5000d3ee5c1ef4de67d`. Ranked permits use the existing state table; live sends use the existing lifecycle and Herdr send path. Fixed the new Herdr argument shape rejected by its contract check. No open Critical or Important findings.
- **Spec:** All ranked paths in scope redeem. Preparation without a pin can still happen before a grant, but it starts nothing. The CLI logs prove the exact ID is used and the label goes on before either terminal launch or live delivery. Factory child workers are outside this build-slot workflow. No open findings in scope.
- **Risk:** The receipt stays on disk across uncertain redemption or submission. The tests prove a retry cannot submit the same turn again, including when Docket has already removed the `launching` entry. A refusal before submission can return the slot; a failed Herdr send cannot. The new launcher needs the nwi.33 Docket wire shape for ranked work and refuses old ranked grants without an ID. Live Docket/Herdr evidence is pending on the coordinator's next real grant. `models.md` still describes a generic manual review send; it was outside this brief. For a `resume` grant, follow the updated slot docs instead.

## Final gate

Herdr `t70k` exited 0 at `b6d1539bff24d77fe79a747fe305022e8b5b5da6`. It printed `check_gate sk-xr6.74: ok` and `gates feat/sk-xr6.74-slot-redeem: ok`. `builds/sk-xr6.74/gates.json` records all seven exits as 0. From the main checkout, under `nice -n 19`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.74 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

## Remaining work

The coordinator has the live-check request: at the next real grant, observe the same ID under `launching` and then the ticket under running, without a `Started without a slot grant` warning. The build did not consume a real grant for testing. No interactive test sessions were started. Finished gate terminals: `t70g` (failed first pass) and `t70k` (passed final head).
