## Summary

```text
test_launch.py (fix round 1 after main merge e6e1906 / PR #160)
  DEFAULT_MODEL <- brief-template.md line 1 (instead of hard-coded Astra)
  test_fallback_new_build_uses_first_listed_unlimited_then_reset_restores_default
    limits DEFAULT_MODEL -> fallback to other/custom -> new build uses other/custom -> reset-limit restores DEFAULT_MODEL
  test_fallback_expiry_and_explicit_pin
    expired DEFAULT_MODEL mark -> prepare uses DEFAULT_MODEL; explicit --model still wins
```

- Updated `skills/dispatch/scripts/test_launch.py` (`c9797031ba0a98ce176c23263bbfaeb2e735727c`) so the two default-model fallback tests read `DEFAULT_MODEL` from `skills/dispatch/brief-template.md` instead of hard-coding `openai-codex/gpt-6.3-astra`.
- Left merged `skills/dispatch/models.md` and all other files untouched.

## Evidence

Nothing interactive to try directly; test-only fix verified against both system Python 3 and Python 3.9.

- **Before (`d9e2e86`, `gate-fail-1.log`):** `test_fallback_expiry_and_explicit_pin` and `test_fallback_new_build_uses_first_listed_unlimited_then_reset_restores_default` failed after PR #160 changed `brief-template.md` line 1 to `google-ai-ultra/gemini-4-neon`.
- **After (`c9797031ba0a98ce176c23263bbfaeb2e735727c`):**
  - Focused fallback suite (`test_launch.py -k fallback`): 8/8 OK on Python 3 (9.904s) and 8/8 OK on Python 3.9 (8.410s).
- **Recorded gates at HEAD `c9797031ba0a98ce176c23263bbfaeb2e735727c`:**
  - Command: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vce --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'nice -n 19 env UV_PYTHON_PREFERENCE=managed uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')`
  - Result: `check_gate sk-vce: ok`, `gates feat/sk-vce-model-fallback: ok`.

## Merge Danger

**Door:** two-way

**Blast Radius:** low

- Test-only change in `skills/dispatch/scripts/test_launch.py`; adapts automatically to future `brief-template.md` default changes.

## Review notes

- **Standards:** Clean; reads the template's default model through the same single-line format `launch.py:default_model()` uses.
- **Spec:** Preserves both assertions requested by `t2j7` (limited default falls to first listed unlimited fallback; reset/expiry returns to default) without altering `models.md` or production scripts.
- **Risk:** None; Python 3.9 full `skills/dispatch/scripts` suite is now empirically verified in addition to system Python 3.
- **Unverified:** Live end-to-end provider 429 and Bifrost `/bifrost pin` against a real Pi session (verified with fakes per brief).
