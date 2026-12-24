# sk-xr6.68 build report

Commit: `f151a85c59c1304ed4ed664fa24a4eb0c39b7c5f` on `fix/sk-xr6.68-after-pick-round`. Base: `6538341aac230397d1986f8af09e4bffe7465e00`. Worktree clean.

## Changed

- `skills/dispatch/scripts/launch.py` asks for or accepts `after_pick` for a live send when the loop records the validated pick and the after-pick stage predicate holds. The existing admission and redemption checks apply to that job. A confirmed send records the allowed `design → build` move without a recovery event or a review correction. A refused send leaves the stage at `design`.
- `skills/dispatch/scripts/test_launch.py` drives `launch.py design` and `round --from` against fake docket and Herdr. It covers the existing grant, a queued ask, enforced redemption, rejection of a `fix_round` grant with byte-identical rollback, a refused send, and ordinary `fix_round` behaviour. `launch.py design` and new-terminal after-pick starts are unchanged.
- `.claude/skills/verify-factory-stage-log/` models a live non-prototype build after the pick and the confirmed send. A mutant removes the `('after-pick round', 'design')` row and must trip `StartTracked`. `skills/dispatch/launch.md` identifies when to rerun `round` rather than `go` on an `after_pick` grant.

## Evidence

- Red: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_live_after_pick_round_sends_on_existing_grant` failed with `slot granted to after_pick, not fix_round` (exit 2 from the CLI).
- Green: the original repro and eight companion CLI tests passed. They check the actual send, slot calls, persisted loop stages, and docket stage. The mockups-only round, new-terminal after-pick start, and step-up still use their existing paths.
- TLC checked 848 no-fault states and 3,167 one-write-fault states with no invariant violations. The mutant gate exited 0, so all mutants were caught.
- `docket check` reported `valid: true`, with unrelated repo warnings and no errors.

## Review notes

- **Standards:** No Critical or Important findings. The transition is a row in the existing stage table, not a separate state machine; Python 3.9 compatibility was gated.
- **Spec:** No open findings. The accepted, rejected, and ordinary-fix paths match the ticket. No changes to docket, `closeout.py`, or sibling build areas.
- **Risk:** No open Critical or Important findings. CLI evidence shows the wrong grant neither redeems nor sends and restores the loop and brief state. A refused send does not move the stage; a confirmed send logs one allowed move without the regular fix-round logger adding a correction. This was not exercised against live docket/Herdr. As with new-terminal starts, a forced process exit between send confirmation and the stage write is outside the stage-log model's guarantees.

## Final gates

Herdr `t621`, exit 0. No interactive test sessions started. Receipt: `builds/sk-xr6.68/gates.json`, passing HEAD `f151a85c59c1304ed4ed664fa24a4eb0c39b7c5f`.

```text
check_gate sk-xr6.68: ok
gates fix/sk-xr6.68-after-pick-round: ok
```

Recorded in order via `closeout.py gate sk-xr6.68`, one `--gate` per line (all exit 0):

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No remaining build work. Publication and ticket close-out are with the coordinator.
