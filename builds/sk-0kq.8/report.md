## What changed

Commit `51e3f6afa1b5889bdfac265e78238e57db31370f` on `fix/sk-0kq.8-credit-resume`.

- `resume` skips a recorded limited model, preserves the harness and session, and logs the switch as a `fallback` event. `restart` and factory model policy are unchanged.
- For an exited Pi build, `fallback` checks the matching worktree session named in Pi's exit hint. If the saved assistant response contains a provider limit error, it requires a resume grant, marks the failed model, and reopens the same session on the fallback model. Continuation goes to the new terminal. Unrelated or superseded errors still produce `inspect stopped build`.
- For a live Pi build, the existing in-place switch now also requires the resume grant. The current-round report guard is unchanged: an older report at a different path does not block it, but a live merge-approval session with its current report still present does.

## Evidence

- Red first via `python3 -m unittest` from `skills/dispatch/scripts`: `test_launch.LaunchTest.test_resume_skips_limited_model_and_logs_fallback` observed the Anthropic launch instead of Sol; `test_launch.LaunchTest.test_fallback_resumes_finished_pi_build_on_credit_error` reproduced `launch: inspect stopped build: hc get t9` with a finished row and a saved native credit error. Both passed after the fix.
- CLI tests used fake Herdr and Docket with temporary session and limit files. They proved same-session continuation on the new terminal with the existing committed and dirty worktree intact, rejected non-limit and superseded errors, and observed no terminal launch, switch, or send on waiting grants. The current-report refusal and restart regression tests passed.
- A synthetic OSC probe on installed Herdr showed a live `error` status becoming `status: null` on exit. Installed Pi's code emits `To resume this session:` followed by its resume command; local saved Pi records confirmed the native assistant `stopReason` and `errorMessage` fields. No real provider call or live recovery rehearsal was run. Probe terminals `t342`, `t343` and gate terminal `t349` exited; no child agents were started.

## Review notes

- **Standards:** Ready. Reused the exact resume launcher, rather than a second terminal-start path, and kept the live switch and stopped reopen effects separate. Documented the new behavior in `skills/dispatch/models.md`; no new loop record fields.
- **Spec:** Ready. Both CLI regressions, unrelated-error refusal, grant checks and restart contract covered. The coordinator confirmed that preserving the current-report guard is intentional. Exited fallback refuses if it cannot identify a matching saved Pi session; it does not infer an error from terminal prose.
- **Risk:** Ready. The CLI tests establish (proof level 4) that recovery uses the verified session, keeps the worktree and branch, and cannot open or send before the resume grant. The real Herdr probe confirmed why a finished terminal's status is not sufficient. Verify the grant adapter and `fallback` event call after merging sk-sj4 and sk-xr6.13; those siblings were not in this build's base.

## Final gate

`closeout.py gate sk-0kq.8` recorded all three commands, in order, as exit 0 for HEAD `51e3f6afa1b5889bdfac265e78238e57db31370f` in `builds/sk-0kq.8/gates.json`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final output: `check_gate sk-0kq.8: ok` and `gates fix/sk-0kq.8-credit-resume: ok`. `git diff --check` passed; worktree clean.
