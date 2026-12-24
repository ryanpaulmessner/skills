# sk-xr6.77 — stopped builds outside Go

## Changed

- `skills/dispatch/scripts/go-state.py` adds a stopped build to `needs_attention` even if `docket stalled` omits its ticket. The live address must match the current `loop.md` terminal, carry the ticket label, and belong to the coordinator's ticket scope. Issue chats, scratch terminals, working builds, tickets already in the stalled rows, and builds with a report newer than the current brief do not enter through the new path.
- The new rows use the existing `turn_ended`, `build_blocked`, and `build_error` kinds and make the board `work`. A failed or incomplete Herdr read exits 1 without emitting a board. No changes to docket, launch, closeout, or the wake schedule.
- `skills/dispatch/scripts/test_go_state.py` exercises the CLI with fake docket and Herdr. `skills/dispatch/scripts/test_harness_question.py` now gives its fake a working build in the live listing.

## Evidence

- Red: `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_stopped_live_build_without_go_wakes_the_coordinator` failed at `needs_attention`: `[]` instead of `[{'id': 'x-2', 'kind': 'turn_ended', 'terminal': 't0'}]`. The stopped-build detection had only used `docket stalled`.
- Green: `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py` ran 77 tests, `OK`. Both docket board formats passed the no-Go, report freshness, and deduplication cases; the suite also covered label/address/scope exclusions, status mappings, a build resuming during the read, and failed or incomplete Herdr reads. `nice -n 19 python3 skills/dispatch/scripts/test_harness_question.py` ran one test, `OK`.
- `docket check` in the main checkout returned `valid: true`, `errors: []`, and warnings on other tickets. `git diff 3c420155bb5c0dc6fca9ad0fd70e68fa2751f15f...HEAD --check` passed. The worktree was clean after the final gates.

### Live `go-state.py --grants`

The build shell lacks GitHub credentials by design and failed closed on the pull-request read. The coordinator ran the branch script from the main checkout in its authenticated shell, exit 0, and saved `builds/sk-xr6.77/evidence/go-state-live.json`. The runner code in that check matches final HEAD; the follow-up commit only changes a test. Both live rows have inherited Go. No live stopped build outside Go was available, so the fake-docket/Herdr CLI regression is the positive proof for that case.

```json
{
  "pending_instructions": [],
  "go_outside_queue": [],
  "board": "work",
  "waiting_for_slot": [
    {
      "id": "sk-xr6.76",
      "prepared": false
    },
    {
      "id": "sk-xr6.78",
      "prepared": false
    }
  ],
  "needs_attention": [
    {
      "id": "sk-xr6.21",
      "kind": "turn_ended",
      "terminal": "t3vb"
    },
    {
      "id": "sk-xr6.23",
      "kind": "turn_ended",
      "terminal": "t3vd"
    }
  ],
  "unreported": [],
  "stale_holds": [],
  "finished_epics": []
}
```

## Review findings

Reviewed against `3c420155bb5c0dc6fca9ad0fd70e68fa2751f15f`.

- **Standards: Ready.** No open findings. Native status handling is a mapping, not a new lifecycle. The CLI tests use fakes only at the command boundaries and run under Python 3.9. The first full gate caught an outdated Herdr fake in `test_harness_question.py`; the follow-up commit updated that fixture without weakening its assertions. Declined: unrelated legacy-board cleanup.
- **Spec: Ready.** No open findings. A stopped, recorded build outside Go makes `needs_attention` and the board actionable. The current report, stalled row, scope and labels supply the requested exclusions. Incomplete Herdr reads remain unknown. Declined: sending a new wake notification; the ticket concerns what the next wake reads.
- **Risk: Ready.** The safety fact is that a row requires a matching loop address and ticket label, with no duplicate stalled row. CLI checks of wrong labels and addresses, issue chats, scratch terminals, held and already-stopped rows, and a terminal resuming during the read prove this at level 4. The authenticated run verifies compatibility with the live clients. An unavailable Herdr read can now block a board when an unaccounted local loop needs verification; that is the requested fail-closed behaviour. Declined: deploying the branch or changing how pull requests are read.

## Final gate

Passing HEAD: `34a59e2c93e57eac1fd775d68f4cc710a9cc84d0`. Commits: `fab7479e82f243f1bd0a6eb4e5a784ad209532d0` (fix and CLI regression), `34a59e2c93e57eac1fd775d68f4cc710a9cc84d0` (integration fixture). The receipt at `builds/sk-xr6.77/gates.json` records the passing tip and cached target base `39dc0b603908d6f430acaf01ca3c07a1bbfe7df6`.

Ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.77` from the main checkout with these `--gate` arguments, in order. Each exited 0:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

```text
check_gate sk-xr6.77: ok
gates fix/sk-xr6.77-nogo-stopped: ok
```

Passing gate terminal `t6pq` exited 0. First gate terminal `t6pb` exited 1 on the fixture mismatch (`builds/sk-xr6.77/gate-fail-1.log`). Both are finished; no test agent sessions or previews were started.

## Remaining work

No known build work remains. No stopped no-Go terminal was available for the live positive check. Publication and ticket close-out belong to the coordinator.
