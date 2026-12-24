# sk-mlw report: restart resumes a fix round at correct

Status: complete. Tip `f50ed5493f46dc40bc153f417a55b07bf666875d` on `fix/sk-mlw-restart-resume-at` (base `ec69d30`). Not pushed; no PR opened.

## What changed

- `skills/dispatch/scripts/launch.py`
  - New `restart_resume_at(ticket, design_round)`: `design` for a design round; otherwise `correct` when the stage log's last stage is `correct`; otherwise `build`. If the stage log can't be read it returns `build`, and `factory_event` reports the read failure as before.
  - The `restart` branch of `start` passes `resume_at=restart_resume_at(...)` to the recovery `factory_event`. It replaces `destination = {} if recovery_grant else {'resume_at': ...}`.
  - Behaviour change to note: the step-up restart (`recovery_grant`) used to write no `resume_at`, so `factory_event` wrote the logged stage. It now goes through the same mapping. For `correct` and `build` the result is identical; for any other logged stage (e.g. `prepare`) it now writes `build`.
- `skills/dispatch/scripts/test_launch.py`
  - `failed_start` takes an optional `design` (it grants `design_round` when set).
  - New helper `move_stages` (appends stage moves, sets `stages.json`) and `last_recovery`.
  - New tests: restart in fix round → `correct` (the red one), restart in build → `build`, restart in design round → `design`, resume in fix round → `correct`, fallback in fix round → logs `correct`.

Unchanged on purpose: `factory/factory.yaml` (its recovery edge `held → return_to` with `return_to_only` already allows `correct`), `closeout.py` (writes no recovery event), `loop_record.py`, and the `resume` and `fallback` writers in `launch.py`. Those two write no explicit destination: `factory_event` defaults `resume_at` to the logged stage, which is already the stage the build is in. The new tests pin that.

## Evidence

- Red first: `test_restart_in_fix_round_resumes_at_correct` failed with `'build' != 'correct'` before the fix. The other new tests passed before the fix, as expected, since they pin behaviour that was already correct.
- Green: `restart`, `resume`, `fallback` subset of `test_launch`: 93 tests, OK.
- Design-round mapping checked against `FACTORY_STEPS` (`launch.py:695-709`): `('launch design round', 'design') → design`, `('launch', 'design') → build`. So a `design` stage without a design round leaves through `build`, which is what the helper returns.
- Spec: `docs/specs/factory-runner.md:362` and `:442` require `resume_at` to equal the held row's `return_to`. The fix produces that for a fix-round hold.

Gate run (closeout.py gate sk-mlw, terminal t7sk, exit 0, `gates.json` at `builds/sk-mlw/gates.json`, tip `f50ed54`):

```
python3 scripts/check.py                                              exit 0
python3 .claude/skills/verify-factory-stage-log/check.py              exit 0
python3 .claude/skills/verify-factory-stage-log/mutants.py            exit 0
python3 .claude/skills/verify-merge-approval/check.py                 exit 0
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts   exit 0
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts    exit 0
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts   exit 0
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts   exit 0
```

Also: `verify-factory-stage-log/check.py` printed `check: no rule breaks` (NoFaults 910 states, OneFault 3408 states). `verify-merge-approval/check.py` printed `check: no rule breaks (up to 2 world changes per run)`. `scripts/check.py`: `68 skills, ... 0 errors`.

Gate command used (`--gate-timeout 5400` added, as the other sessions use it; the other gate flags are as in the brief):

```
closeout.py gate sk-mlw --gate-timeout 5400 --gate 'python3 scripts/check.py' --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' --gate 'python3 .claude/skills/verify-merge-approval/check.py' --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

## Review notes

- **Standards:** no Critical or Important findings. The new docstring line is over 120 characters; `launch.py` already has 16 such lines at base, so I left it. Minor: `move_stages` repeats the inline stage-move pattern already in `test_fix_round_after_publish_gates` and `test_fix_round_at_merge_approval_logs_review_correct`. I did not refactor those (the brief rules out tidying).
- **Spec:** all requirements met (fix round → `correct`, design round → `design`, otherwise `build`; `resume` and `fallback` checked, no change needed). Scope: only the recovery destination line and one helper changed. The step-up behaviour change above is the one item beyond the literal "fix round" case; it is consistent with the stated rule.
- **Risk:** the persisted value is still a plain string in the same `recovery` row; no reader in this repo parses the new values differently. Concurrency: `restart_resume_at` reads the stage log once, then `factory_event` reads it again. A stage move in that gap would make the recovery's `resume_at` and its `stage` field disagree. Restart runs under the coordinator's own lock path and nothing in this repo moves stages during a restart, so I judged it unreachable in practice; not fixed.
- Declined to judge: how Foreman's runner consumes `resume_at` (outside this repo); whether the sk-xr6.91 rows need replay (the ticket's "How to check" is for Foreman).

## Remaining work

- None in this worktree. Not pushed, no PR. Coordinator publishes.
- Not verified here: replaying `builds/sk-xr6.91/loop.md` rows 47 and 56 against the runner (Foreman's check).

## Try it

Not user-facing. No preview, walkthrough or browser checks (brief: none).
