# sk-xr6.76 build report

## Changed

`skills/dispatch/scripts/instruct.py` adds a `Done` + `done` table row that retries the release without writing another note or comparing the supplied evidence with the saved evidence. The release checks which stop became unbound at that completion, checks for current binding stops, and releases only a hold waiting on an eligible stop. Other outcomes and the stop instruction path are unchanged.

Commit: `21afc33be35a97aa0cf6c8ba74bb48cf3510d5aa` on `fix/sk-xr6.76-resume-replay`. Worktree clean. Only `instruct.py` and `test_instruct.py` changed.

## Evidence

- RED: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py -k test_resume_done_replay_releases_interrupted_hold`. The fake docket refused the first release after persisting the note. The replay failed on `refused: illegal transition done -> done`.
- GREEN: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py` ran 15 tests, all OK. The replay releases the hold without changing notes, then succeeds as a no-op on another replay. The tests also cover ordinary completion, replacement holds, newer binding stops, and refusal of all three other statuses.
- Mutation check: removing the current binding-stop check made `test_resume_done_replay_does_not_release_while_new_stop_binds` fail because the hold disappeared. Restored the check and reran the module successfully.
- `docket check` in the main checkout returned `valid: true` with unrelated records warnings.

## Review findings

- **Standards — Ready.** No open issues. The replay transition is table data; the CLI adapter runs its effect. Existing tests are unchanged.
- **Spec — Ready.** No missing criteria or scope changes. The crash-replay test uses different evidence on the retry and verifies the notes remain unchanged. Docket, go-state, launch, and closeout code are untouched.
- **Risk — Ready.** A replay can release only a hold tied to a stop that its saved completion unbound, and only if no stop currently binds. The replacement-hold and newer-stop CLI tests exercise those checks through the fake docket (proof level 4). Did not touch a live hold or force-kill a live coordinator.

## Final gates

Ran the following ordered `--gate` arguments through `closeout.py gate sk-xr6.76` from the main checkout in Herdr terminal `t6kz`. All seven exited 0 at `21afc33be35a97aa0cf6c8ba74bb48cf3510d5aa`:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Terminal output:

```text
check_gate sk-xr6.76: ok
gates fix/sk-xr6.76-resume-replay: ok
```

Receipt: `builds/sk-xr6.76/gates.json` in the main checkout. It records local tracking base `3c420155bb5c0dc6fca9ad0fd70e68fa2751f15f`; the code review used the brief's base `4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2`.

No implementation work remains. No test-agent terminals or preview were started. `t6kz` finished and is available for coordinator cleanup. Publication and ticket close-out remain with the coordinator.
