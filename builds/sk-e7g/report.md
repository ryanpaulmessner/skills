# sk-e7g build report

## What changed

- `skills/dispatch/scripts/launch.py`: `start` honors the latest recorded switch. If the requested model is marked limited, it picks a listed fallback and logs a `fallback` event after startup is confirmed. Unswitched default and complex preparations still follow current factory policy. An explicit `go --model` still overrides a limit for that launch.
- Start, restart and resume share the limit-aware picker. Restart retains its existing selection rules, and resume keeps the original session and harness. Fallback order and limit marks are unchanged.
- A successful `fallback` continuation from `prepare` logs one move to `build`, or to `design` for a mockup round. A fallback in an already-running build does not change the stage. The stage model checks the startup-failure path, and a new mutant proves it catches a missing transition.
- `skills/dispatch/models.md` documents the startup behavior.

## Evidence

The CLI fixtures use fake Herdr and a temporary `limited.json`. Before the fixes, the Haiku preparation launched Haiku instead of the latest recorded Opus switch; the limited Sonnet preparation launched Sonnet instead of Opus; the recovered startup logged zero `prepare → build` moves; and resume used the limited Astra pin instead of reopening the same Pi session on Sol. Each regression test failed on that result before the fix. The final suites pass those checks, existing live switch and restart checks, and the explicit `go` override check.

The first full gate also caught a regression in unswitched preparations after the factory builder changes. Commit `32fba0f` restored that behavior. The focused rerun passed all 8 tests, including `test_builder_model_comes_from_worker_file_on_next_launch`.

## Review notes

- Standards: Ready. The model choice shares one helper, and `FACTORY_STEPS` declares the new stage changes. No open Critical or Important findings. Fallback order rules were outside this review.
- Spec: Ready. The requested CLI cases pass; the factory-refresh regression found at the first gate is fixed. Kept live in-place switches and restart behavior. No browser or live provider testing was required; the checks use the real CLI with fake Herdr.
- Risk: Ready on this base. The load-bearing fact is that a recovered build writes to the existing loop and reuses the recorded session or terminal. The CLI tests check the single initial launch, one allowed stage move, same-session resume argv, and unchanged marks when startup skips an existing limit. TLC reports zero rule breaks in 288 no-fault states and 1,414 one-fault states; the dropped startup-fallback row triggers `StartTracked`.

## Integration

PR 250 (`sk-0kq.8`) was not in the assigned base or in local `main` at close-out. It overlaps the resume and fallback hunks. When integrating, keep PR 250's `resume_session` and finished-Pi recovery, route resume selection through `available_model`, and give the confirmed finished-Pi continuation the same startup stage step. Keep one fallback event per resume. Rerun the gates on the integrated head. That combined head was not tested here.

Commits: `d727811698a309dc54d5f54b923bb1dda368d9ef`, `32fba0fab39eb5204ec451d0f267a89616fbd789`. No child terminals were started.

## Final gates

Passing HEAD: `32fba0fab39eb5204ec451d0f267a89616fbd789`. All five commands returned exit 0 in [gates.json](gates.json):

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py
```

```text
check_gate sk-e7g: ok
gates fix/sk-e7g-start-model: ok
```

`git diff --check` passed. `docket check` in the main checkout returned `valid: true`, zero errors and three warnings for other tickets. The worktree is clean.
