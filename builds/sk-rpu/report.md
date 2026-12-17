# sk-rpu

Commit `56614c7f29dd0362c00f2c26b790ef81aa146bea` on `fix/sk-rpu-nested-pi-logs`. No push or PR.

`launch.py` now checks for real, wholly untracked `.pi` directories at any depth. `closeout.py` shares the check via its existing LAUNCH import. Publish leaves the directories intact; retire removes the validated directories before Git removes the worktree. The rule covers all harness state, not just logs, matching the existing root policy.

## Evidence

Five focused scratch-Git CLI tests failed first (9 failures including subtests): publish, round and retire refused `?? skills/dispatch/.pi/jev-lens.log`. In mixed trees both commands blamed that log rather than the symlink, ordinary file or untracked file alongside committed config. All five passed after the fix (2.166s). Publish preserved both logs without publishing them; round accepted `sub/.pi/x.log` too.

## Standards

Ready. One production definition; separate scratch fixtures exercise both CLIs. No findings fixed or open.

## Spec

Ready. Reviewed `cb315de0dc8d63c9df8d1a439c5404a89e0ef3a8...HEAD` against sk-rpu and the brief. No missing or extra behavior found. No findings fixed or open.

## Risk

Ready. Retirement consumes only validated directories, not a recursive search. Scratch CLI retirement passed with root and nested logs. A direct probe of the shipped helper with real Git and a simulated stale status for the final case printed `OK: literal CR/brackets, tracked edit, mixed .pi, symlinked parent including stale status`. No findings fixed or open. Assumes the recorded worktree remains single-writer during removal. No axes skipped.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 245 tests in 100.463s, OK
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 245 tests in 80.491s, OK
- Same Python 3.9 command with `-s scripts`: Ran 5 tests in 0.134s, OK
- `git diff --check` clean; `docket check` valid, errors [], legacy_skipped 28.

No child terminals started. Removed the root harness log; git status was clean. No implementation work remains. Coordinator owns publication and ticket closure.
