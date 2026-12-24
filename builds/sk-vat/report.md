# Build Report: sk-vat

## Summary / What changed

Per coordinator scope change (factory spec Q8), the per-repo `.agents/dispatch-models` list and its `launch_model()`/`order()` precedence changes were removed in `293bfcb`. What remains on `fix/sk-vat-model-choice` (net diff against `d0b02054d3e03d89a9b1585499d1f3efdccac209`: 5 files, `+214/-4`):

- **`skills/dispatch/scripts/model_fallback.py`**:
  - Added `startup_refusal(address, status=None)` to detect a usage-limit refusal during startup confirmation from either Herdr's native error status (`status.state == 'error'` with a limit-matching `msg`) or the visible screen (`hc read --lines 0`, handling Pi rules/`/bug` hints/footers, `agy` quota menus, and bare exited-process error lines while still rejecting non-limit errors and quoted examples).
  - Left `order()` and `choose()` unchanged (no conflict with `sk-flt`).
- **`skills/dispatch/scripts/launch.py`**:
  - Updated `STARTUP` and `step()` so `status == 'error'` transitions immediately to `('unconfirmed', 'diagnose')` even when `turn >= 1`, instead of falsely confirming startup.
  - Updated `confirm()` to accept `ticket` and `model` (passed as `model=None if live else selected` from `start()`). When startup hits `status == 'blocked'` with a limit refusal or exits unconfirmed with a native/screen limit refusal, `confirm()` marks the valid canonical model in `limited.json` via `fallback.update()`, records `- Usage limit:` in `loop.md`, and raises `ValueError` without retrying on another model or claiming the ticket. The next launch's `launch_model()` skips the newly marked model.
  - Left `default_model()`, `launch_model()`, and `switch()` unchanged.
- **`skills/dispatch/models.md`**:
  - Updated the **New launches, limit holds and limit resets** bullet (line 11) to state that line 1 of `brief-template.md` is only the last resort when no host default is set, and that a first-turn usage limit marks the model in `limited.json` immediately and exits without retrying.
  - Left `brief-template.md` and the in-place switch paragraph (line 17, `sk-0l2`) untouched.
- **`skills/dispatch/scripts/test_model_fallback.py`** & **`skills/dispatch/scripts/test_launch.py`**:
  - Added `test_startup_refusal_reads_native_error_or_screen` covering native error status, Pi screen with rules/`/bug` hint, `agy` quota menu, bare exited-process error, non-limit/quoted refusals, and unreadable screens.
  - Added `test_startup_first_turn_usage_limit_marks_model_without_retrying` (verifying native `error` with `turn=1` marks `limited.json`, logs `Usage limit`, does not retry or claim, and the next launch skips the marked model) and `test_startup_screen_refusal_and_non_limit_error` (verifying `agy` `blocked` quota menu, Pi screen refusal without native `msg`, and non-limit `401` leaving `limited.json` untouched).

## Evidence

### TDD (RED -> GREEN)
- `model_fallback.startup_refusal`:
  - RED: `python3 -m unittest discover -s skills/dispatch/scripts -p "test_model_fallback.py"` -> `AttributeError: module 'model_fallback' has no attribute 'startup_refusal'`.
  - GREEN: 10 tests OK (`Ran 10 tests in 0.004s`).
- `launch.py` startup usage-limit marking:
  - RED: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_startup_first_turn_usage_limit_marks_model_without_retrying test_launch.LaunchTest.test_startup_screen_refusal_and_non_limit_error` -> `AssertionError: 0 != 1` (both falsely confirmed startup on `turn=1` despite `error`/`blocked` status).
  - GREEN: 2 tests OK (`Ran 2 tests in 1.993s`).
- Post-Q8 focused check:
  - `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_model_fallback test_launch.LaunchTest.test_startup_first_turn_usage_limit_marks_model_without_retrying test_launch.LaunchTest.test_startup_screen_refusal_and_non_limit_error` -> `Ran 11 tests in 2.373s / OK`.

### Final gates recorded at HEAD `293bfcb937c39be28844ffc79429f632910708f4`

Command:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vat \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Exact gate list:
1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output (exit code 0):
```text
check_gate sk-vat: ok
gates fix/sk-vat-model-choice: ok
```

## Review findings (against `d0b02054d3e03d89a9b1585499d1f3efdccac209`)

- **Standards**: Clean. Python 3.9+ compatible (verified via `uv run --python 3.9`), all edits strictly within allowed files, no conflicts with `sk-0l2` (`switch()` / `models.md` line 17) or `sk-flt` (`choose()`).
- **Spec**: Clean against the updated Q8 scope. First-turn usage limits (native error status or screen refusal, Pi or `agy`) mark `limited.json` immediately and report without retrying; the next launch skips the marked model; `models.md` documents `brief-template.md` line 1 as last resort; per-repo `.agents/dispatch-models` list and precedence changes removed.
- **Risk**: Clean. `limited.json` is written only via `fallback.update()` (atomic + `limited.lock`) and only for valid canonical specs (`fallback.valid(model)`); `confirm()` passes `model=None` when reusing an already-live terminal (`live` is set) so a limit is never misattributed; non-limit errors and quoted examples do not mark `limited.json`. (An earlier Risk finding on `test_model_fallback.py` isolation for `REPO_MODELS` was fixed and later became moot after Q8 removal.)

## Remaining work

None for `sk-vat`. Per-repo model lists and defaults move to the shared factory / per-repo factory files per Q8.

## Commits & Metadata

- Branch: `fix/sk-vat-model-choice`
- Passing HEAD: `293bfcb937c39be28844ffc79429f632910708f4`
- Commits:
  - `1d4054d` `feat(dispatch): add per-repo model list and startup refusal helper (sk-vat)`
  - `2d38d17` `feat(dispatch): apply repo model precedence and mark startup usage limits (sk-vat)`
  - `dfcec6e` `docs(dispatch): document repo model precedence and startup limit marking (sk-vat)`
  - `293bfcb` `chore(dispatch): drop per-repo model list per factory Q8 scope change (sk-vat)`
- Child terminals started: None.
