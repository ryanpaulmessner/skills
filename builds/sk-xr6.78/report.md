# sk-xr6.78 — Recorded serial publishing

## What changed

`closeout.py publish --serial` starts a recorded chain. `publish --after <ticket>` records a docket hold linked to the predecessor and waits on that ticket’s publish lock. The successor starts when that lock clears, whether the predecessor opened its PR or failed. Active publishes are accounted for by a hold naming their terminal, not by a `ticket` label, so they do not occupy build slots. The active hold is removed on exit or replaced by the normal PR review hold. `go-state.py` flags abandoned queue holds once the waiter no longer owns its reservation.

The coordinator’s launch recipe and stale-hold recovery are in `skills/dispatch/closeout.md` and `skills/dispatch/go-queue.md`. No Docket, dotfiles, slot handling, or UI changes. No real publication was attempted from the build.

## Phase 1 measurement

Three un-niced gate runs at `2773f5126fc098ba9718b2843438ff264ad06a48`, in separate scratch clones and Herdr terminals. At 15-second sampling, the baseline minute had a median one-minute load of **16.09**, range **15.73–16.96**, and peak **1196 zombies**. With three concurrent gates the load median was **33.93**, the peak was **40.32**, and peak zombies were **1257**. All three terminals were killed at **585.1 s** on the first sample above 40 and had exited with code 129 by **585.2 s**. No gate failure was reported before the abort; none completed all seven gates. Unrelated gates were running, so these are host-wide observations rather than attribution to the supervisor. The coordinator chose serial mode. Raw samples: `evidence/phase-1.md`. The three scratch clones were deleted after saving the numbers.

## Verification

- The new serial CLI regression reproduced the missing `--after` option before implementation. The final three tests passed: next publish waits on success, proceeds after predecessor failure, and releases its queue hold on SIGTERM. These tests exercise the actual CLI, local Git and fake Docket/Herdr/gh.
- `test_go_state.py`: 70 tests passed. The new board regression checks that a 90-minute-old queue hold stays off `stale_holds` while the waiter holds the lock; without that lock it is reported stale.
- With installed Docket and the installed Stop hook in a scratch checkout, `docket stalled --json` returned `held` for both tickets, with no skipped checks. `docket capacity --json` returned `running: 0`, `ids: []`; `go-state.py` returned `stale_holds: []`; `stalled-go.py` exited 0 with no output. Dropping the waiter's lock without clearing its hold made `go-state.py` report exactly that abandoned hold. Output: `evidence/serial-accounting.md`.
- `docket check` in the ticket checkout returned `valid: true`, no errors, and existing ticket housekeeping warnings unrelated to the diff.

## Review

- **Standards — Ready.** The serial reservation is an opt-in step in the existing close-out plan. Waiting does not retain the checkout lock. Both Python versions passed; no outstanding findings.
- **Spec — Ready.** Replaced the initial active-ticket-label design after the coordinator ruled out slot usage. The active and waiting phases now use only existing Docket hold fields, and the installed-reader probe confirmed accounting without slots. Existing holds are not overwritten; resolve one before entering the serial chain. No outstanding findings.
- **Risk — Ready.** The predecessor's ticket lock remains held through publish and cleanup, and the waiter's own reservation remains held across the handoff. CLI tests proved first-success, first-failure, and interrupted-waiter paths. Cleanup uses the reserved ticket IDs and checks the hold's owner, reason and wait target before releasing it. No live GitHub publish was tested. A hard kill that bypasses cleanup leaves a record for the coordinator to inspect and release; an active hold over an hour old is intentionally surfaced for inspection.

## Final gate

Commit and passing HEAD: `dc330c926dcb7b6a6bc23ad655f0a69401281d99`, reviewed against `2773f5126fc098ba9718b2843438ff264ad06a48`. The gate ran in Herdr `t6x0` from the main checkout with an outer `nice -n 19`, targeted the build worktree, and returned exit 0:

```
check_gate sk-xr6.78: ok
gates feat/sk-xr6.78-publish-queue: ok
```

The exact ordered arguments to `closeout.py gate sk-xr6.78`, each supplied as one `--gate`, are recorded in `gates.json` with `exit: 0` at the passing HEAD:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

All owned Herdr helper terminals have exited: baseline sampler `t6vw` (stopped before launch), measured sampler `t6vx`, measured gates `t6vy`, `t6vz`, `t6w0`, and final gate `t6x0`. No remaining build work; publication belongs to the coordinator.
