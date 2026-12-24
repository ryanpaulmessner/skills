# sk-xr6.82 round 2: Preserve the legacy supervisor entry point

## Changed

`closeout.py` again accepts the original `_supervise_gate parent command lock…` invocation. An older publish already in memory can start the newer supervisor after `sync-main.py` updates the script on disk. Every descriptor in the legacy invocation remains a lock, receives the supervisor PID, and is kept out of the check subprocess. The new runner uses `_supervise_gate_admission parent command admission_fd lock…` instead. Both entry points use the same cancellation and reaping code.

- Admission implementation: `d5b7baa2b44633280283bd051b78bd6fe33454bd`.
- Compatibility fix and regression test: `c2aa2226a23c2b1fe0c331f93a99dbdd450a2c23`. Worktree clean.

## Evidence

`nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_legacy_gate_supervisor_argv_preserves_publish_lock` failed on `d5b7baa` with an empty lock instead of the supervisor PID. It passed after the fix. The test starts the real script with the old argument list and an inherited lock descriptor. It verifies the exact PID marker, that no `HOUSE_GATE_ADMISSION_FD` reaches the check even when set in the caller's environment, and that the check succeeds.

`nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k gate` passed all 58 tests in `t702`. This includes the prior admission and execution deadline tests, live progress, output capture, and cancellation. `docket check` in the main checkout returned zero with unrelated ticket warnings.

## Review findings

Reviewed against `2773f5126fc098ba9718b2843438ff264ad06a48`.

- **Standards:** Two explicit argv shapes share the same supervisor. The test uses the real subprocess boundary, not a mock. Only the three authorized paths differ from base. No open findings.
- **Spec:** The old invocation keeps the lock/PID behavior and supplies no admission channel. The new invocation keeps the agreed deadlines and progress protocol. No open findings.
- **Risk:** Fixed the Important mixed-version publish finding. The safety fact is that the entry point determines the descriptor roles; a lock cannot become admission input when a legacy caller loads the newer script. The red/green subprocess regression proves that boundary at level 4. The reverse rollout (a newer parent spawning a rolled-back script) and macOS were not exercised. No open Critical or Important findings.

## Final gates

Ran this command from the main checkout in Herdr terminal `t706`, with checks executing in the build worktree:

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

`hc wait t706` returned exit 0. The terminal output was:

```text
waiting for main checkout lock (held by launch.py go, pid 1337000)
check_gate sk-xr6.82: ok
gates fix/sk-xr6.82-gate-admission: ok
```

`builds/sk-xr6.82/gates.json` records exit 0 for all seven commands at `c2aa2226a23c2b1fe0c331f93a99dbdd450a2c23` and local tracking base `1c66e6fbb3940e5b1cd1f5000d3ee5c1ef4de67d`. This does not claim a test of a later merged tree. Finished round-two terminals: `t702`, `t706`. No child pi sessions or previews were started.

## Remaining

No skills work remains in this brief. Real docket integration still belongs to `docket-nwi.50`: write and flush `waiting`, `progress <line>`, and `acquired` on `HOUSE_GATE_ADMISSION_FD`, omit the descriptor and variable from the check, and keep stderr fallback if the variable is absent or a write fails. No docket files changed in this build. Publication belongs to the coordinator.
