# sk-xr6.82: Separate gate admission from execution

## Changed

- `skills/dispatch/scripts/closeout.py` keeps the launch-based `--gate-timeout` unless a wrapper announces `waiting`. An announced wait has its own `--admission-timeout` (7,200 seconds by default). `acquired` starts a fresh execution timer. An admission timeout reports `gate never got a slot within …` and leaves a failure log, not a pass receipt.
- Queue progress goes to stderr live. The check's stdout and stderr remain captured. Both timers use the existing process-group cancellation and reaping supervisor. Publish still rechecks the base after gates; there is no new watcher or fetch.
- `skills/dispatch/scripts/test_closeout.py` exercises the protocol over a real subprocess and the `gate` CLI. `skills/dispatch/closeout.md` documents the limits and protocol.

Commit: `d5b7baa2b44633280283bd051b78bd6fe33454bd` on `fix/sk-xr6.82-gate-admission`. The worktree is clean.

## Docket handoff

Docket agreed to `HOUSE_GATE_ADMISSION_FD`, a decimal inherited write descriptor for newline-terminated records. `scripts/gate_slot.py` will write and flush `waiting` immediately before admission, `progress <line>` for queue updates, and `acquired` after taking the lock and before spawning the check. It will keep the descriptor and variable out of the check. If the variable is absent or a write fails, docket keeps going and reports progress on stderr. This build changes no docket files. Docket's change is `docket-nwi.50`, awaiting owner Go per the coordinator; production docket integration was not tested here.

## Evidence

- Red: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_wait_does_not_spend_execution_timeout` failed before the fix with `timed out after 0.8 seconds` while the fake wrapper was waiting 1.2 seconds ahead of a `true` check. It passed after the handshake was wired. The admission-limit test also went red with a false pass when the parsed flag was not applied; the live-progress test went red with `queue position not printed while waiting` before streaming was wired.
- Mutation: making `acquired` retain the admission clock failed `test_gate_times_out_during_check_after_acquisition` with `gate never got a slot within 1.2s` instead of the 0.8-second execution timeout. The mutation was reverted.
- Focused CLI run: 57 gate-related tests passed in `t6yd` before the final test adjustments. The final focused run passed seven tests: queue wait, admission timeout, execution timeout with 12,000 lines captured on each stream, live queue progress, early pipe closure with launch-time fallback, and queued SIGTERM/SIGKILL cleanup on Linux. `docket check` in the main checkout and the precommit manifest check also returned zero; docket reported unrelated ticket warnings.

## Review findings

- **Standards — ready.** The admission handshake has a transition table and a separate I/O adapter. Only the three brief-authorized files changed. No Critical or Important findings.
- **Spec — ready.** All brief cases are covered at the CLI seam. Existing unwrapped and publish timeout checks remain. Confirmed with the coordinator that a base move can still be handled by signalling the run, not by adding a live ref watcher. No Critical or Important findings.
- **Risk — ready.** The load-bearing property is that admission only changes the clock; it does not own the process lifetime or the captured streams. The timed-check test exceeds both pipe buffers and verifies the full failure log. Queued caller SIGTERM and SIGKILL tests verify cleanup and no receipt, and the early-EOF test confirms that plain stderr cannot switch phases. Proof: Linux CLI integration tests (level 4). No Critical or Important findings. macOS was not exercised; its existing parent-SIGKILL limitation is unchanged.

Review base: `2773f5126fc098ba9718b2843438ff264ad06a48`. The final gate receipt lists local tracking ref `9253a3e29fa6e1517d373de0fb3f004e0749d3e3` and the exact tested tip `d5b7baa2b44633280283bd051b78bd6fe33454bd`; it does not claim a test of a later merged tree.

## Final gates

Ran in Herdr terminal `t6yr` from the main checkout, with `nice -n 19` on the launcher. `closeout.py` ran each check in the build worktree:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.82 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

`hc wait t6yr` returned exit 0. The terminal output was:

```text
check_gate sk-xr6.82: ok
gates fix/sk-xr6.82-gate-admission: ok
```

`builds/sk-xr6.82/gates.json` records exit 0 for all seven commands at the passing HEAD above. Finished build terminals: `t6yd`, `t6yr`. No child pi sessions or previews were started.

## Remaining

No skills work remains in this brief. Docket must land `docket-nwi.50` before its real slot wrapper uses the new behavior. Publication belongs to the coordinator.
