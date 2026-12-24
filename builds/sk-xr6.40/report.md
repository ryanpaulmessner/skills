# sk-xr6.40 — Stop gates when their caller is cancelled

## What changed

- `skills/dispatch/scripts/closeout.py`: the gate supervisor survives a kill of the caller’s process group long enough to cancel and reap the gate group. It forwards SIGTERM, SIGINT and SIGHUP, and uses Linux’s parent-death signal if the caller cannot forward anything. The default timeout and two-second kill grace are unchanged.
- The supervisor inherits the existing per-ticket locks and records its PID before starting the command. A later `gate` or `publish` refuses with that PID while cleanup holds the lock. If the caller was killed and cleanup already finished, the next invocation reports the interrupted run and refuses once; the following invocation can run fresh checks. No pass receipt is written for the cancelled run.
- `skills/dispatch/scripts/test_closeout.py`: real Linux CLI regressions for caller and caller-group signals, a stubborn child with redirected output, and both live-lock and post-cleanup refusals. `skills/dispatch/closeout.md` documents interruption and platform limits.

## Evidence

Scratch repo, real `closeout.py gate`, with a gate shell that started `sleep 60` and waited. The probe sent each signal from outside the caller’s group and checked `/proc` for live processes. It reaped the scratch processes after each run.

| Signal target | Before: live gate / child | After: live gate / child | Next gate after cleanup |
| --- | --- | --- | --- |
| Caller SIGTERM | Yes / yes | No / no | Allowed |
| Caller SIGKILL | Yes / yes | No / no | Refused with supervisor PID |
| Caller group SIGTERM | Yes / yes | No / no | Allowed |
| Caller group SIGKILL | Yes / yes | No / no | Refused with supervisor PID |

Before the fix, retry succeeded in all four cases even while the old group was alive. No interrupted run in the after probe left `gates.json`. The caller-SIGTERM regression went red with `cancelled gate survived`; the caller-SIGKILL marker regression went red because the retry returned `0` instead of `2`. The final targeted run passed eight tests, including the publish lock boundary and the existing timeout and receipt tests.

## Review findings

- **Standards — ready.** Important finding fixed: the run/drain/kill/exit lifecycle was implicit in a deadline sentinel; it now has a transition table and a pure `gate_step`, with signals sent by the executor. `git diff --check` is clean.
- **Spec — ready.** All four scratch cases passed on Linux. The real CLI tests also covered SIGINT and confirmed that an aborted caller cannot produce a green receipt. The macOS SIGKILL limitation is documented, not verified on this Linux host. No browser check applies.
- **Risk — ready.** The safety fact is that the existing `flock` remains held by the supervisor after the caller exits, and prior-run evidence survives even after the lock is released. CLI evidence (proof level 5): a test pauses the supervisor, kills the caller, and verifies `publish` refuses with the supervisor PID. A separate test waits for cleanup, verifies `gate` refuses with the same PID and no receipt, then verifies a fresh run succeeds. Receipt format is unchanged. Commands that deliberately detach from the gate process group are outside this guarantee.

## Final gate and handoff

Commit and passing HEAD: `0fbeee082ab117c62d146c4e6dd606d6345b7edd` (clean worktree). Ran `closeout.py gate sk-xr6.40` from the main checkout in Herdr terminal `t59j`, which exited `0`:

```text
check_gate sk-xr6.40: ok
gates fix/sk-xr6.40-gate-cancel: ok
```

`builds/sk-xr6.40/gates.json` pins that HEAD and records exit `0` for these exact `--gate` arguments, in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

`docket check` returned `valid: true` with unrelated existing ticket warnings. No child agent sessions were launched. No remaining build work; publication belongs to the coordinator.
