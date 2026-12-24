# sk-xr6.72 — gate supervisor reaping

## Changed

- `skills/dispatch/scripts/closeout.py`: the Linux supervisor reaps adopted children on every poll and records the real gate status if its `waitpid` collects the gate. It still forwards cancellation to the gate process group first and gives that group the same grace period. At escalation or cancelled exit, it kills its direct children, repeats as Linux reparents deeper descendants to the subreaper, and waits until `waitpid` reports no children. Non-Linux polling and the lock marker are unchanged.
- `skills/dispatch/scripts/test_closeout.py`: added two Linux real-shell regressions at `_supervise_gate`. Existing tests were not modified.
- Commit: `30dc495f8dec112e8b7f9033f0114e6d884b4910`, on `fix/sk-xr6.72-gate-reaper`. Clean worktree; no push or PR. Review base: `93499b8d1dd441b7418e9c75b37b964848dd0b43`.

## Red → green evidence

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_reaps_adopted_zombies_while_running` first measured **250 of 250** adopted zombies while the gate was still running and failed (`250 not less than or equal to 5`). After the fix the focused run measured **0 of 250**, asserted no orphan PID remained after exit, and read the gate's exact status `37`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_gate_cancel_kills_detached_descendants` first failed in both subcases: the separately sessioned child and grandchild both survived the supervisor. After the fix neither PID remained. The real supervisor returned `23` when the gate handled TERM and `137` when it ignored TERM and needed SIGKILL.
- The focused Linux set (both new tests, plus the existing timeout, caller cancellation and lock tests) ran 11 tests and passed on Python 3.14.10 and 3.9.25. Both measured `0 of 250` zombies. `docket check` was valid with existing warnings and no errors.

## Review notes

### Standards — Ready

No open or fixed findings. The transition table still owns cancellation state changes and returns the new cleanup effect; polling and process I/O stay in the executor. No changes outside the two allowed files.

### Spec — Ready

No open or fixed findings. The two red-first regressions cover the reported failures. The existing group kill, grace, signal forwarding, parent death and lock tests passed unchanged. Declined to judge macOS runtime behaviour: this worktree runs on Linux; the non-Linux branch was checked by inspection only.

### Risk — Ready

No Critical or Important findings. Only this supervisor waits on or signals its direct children; it does not infer cleanup completion from a procfs snapshot, which can miss concurrent reparenting. The real CLI tests prove exit-status preservation and that a detached grandchild is gone after cleanup (proof level 4). The Linux cleanup depends on `/proc/.../children`, available on this host; Linux kernels built without that procfs interface were not exercised. Non-Linux execution was not smoke-tested.

## Final gate

The commands below ran in order through `closeout.py gate sk-xr6.72` from the main checkout, targeting the build worktree. Herdr terminal `t6fy` exited **0**. Output:

```text
check_gate sk-xr6.72: ok
gates fix/sk-xr6.72-gate-reaper: ok
```

`builds/sk-xr6.72/gates.json` records exit `0` for all seven commands at tip `30dc495f8dec112e8b7f9033f0114e6d884b4910`:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No implementation work remains in the brief. No fresh test-agent terminals were started. No preview or UI checks apply.
