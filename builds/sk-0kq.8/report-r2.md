## What changed

Merged the fetched `origin/main` at `edec3ad4ae395fd2d75c0f2867f2ed14e18405eb` into the feature branch. Merge commit: `9ac9f82fd905cfaff6cad464b91d992f3884604b`. Worktree is clean; nothing was pushed.

### Conflict resolution

- `skills/dispatch/scripts/launch.py` was the only conflicted file. Kept the branch's limited-model selection and shared session resume, but used main's `build_command` (PR 254) for both explicit resume and stopped-Pi fallback so neither launch inherits GitHub credentials. Kept main's deferred fallback events (PR 243): the loop lock is released before recording the event, and a confirmed model change is logged even if the continuation fails. The running-agy mark-and-refuse behavior, firing no continuation, is unchanged. Main's worker and stage retry paths (PRs 248 and 265) were left intact.
- `skills/dispatch/scripts/test_launch.py` auto-merged. Kept every test from both parents, added assertions that both resume paths are credential-isolated, and added a regression for preserving a confirmed stopped-Pi fallback event when the continuation send fails.

## Evidence

The 11 focused CLI tests passed. They exercised limited resume, exited fallback, unrelated-error refusal, waiting grants, live fallback events, recovery events, restart's recorded-model behavior, credential isolation, runner worker launch, and event logging after a refused continuation. An AST comparison found all 232 first-parent and 239 main launcher tests in the merged file (247 distinct tests, no duplicates or dropped names).

## Review notes

- **Standards:** Ready. Both resume paths use the one credential-isolating command builder. Event callbacks run after the loop lock is released. The feature diff against the merged main parent passes `git diff --check`; the original-base range has two inherited blank lines at EOF (`builds/sk-lnd/brief-r2.md`, `builds/sk-qpu/brief-r2.md`), left untouched.
- **Spec:** Ready. The original slot, restart and refusal behavior is preserved, including the current-round report guard. Where the previous branch only logged stopped fallback after a successful send, main's confirmed-change event behavior wins: a failed send leaves the confirmed switch recorded.
- **Risk:** Ready. Fake-Herdr tests execute the actual credential wrapper against a seeded environment and prove both resume paths remove credentials. They also prove the event survives a refused send without blocking on the old loop lock. No live provider call or fresh Pi session ran this round. Gate terminal `t3j5` exited normally.

## Final gate

`closeout.py gate sk-0kq.8` recorded the following commands in order, all exit 0, for HEAD `9ac9f82fd905cfaff6cad464b91d992f3884604b` in `builds/sk-0kq.8/gates.json`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final output: `check_gate sk-0kq.8: ok` and `gates fix/sk-0kq.8-credit-resume: ok`.
