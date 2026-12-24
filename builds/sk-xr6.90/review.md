# Review: sk-xr6.90 (coordinator t5c8, 2026-12-23)

Read: ticket, brief, report, the diff (launch.py, model_fallback.py, models.md, tests), and the other readers of `limited.json` (go-state.py and recheck.py use `model_fallback.limits()`; docket, foreman and dotfiles don't read the file).

## Standards
No findings. The date decision (`refusal_disposition`) is a pure function. Reads and writes of `limited.json` share one lock (`edit_limits`). Both continuation paths reuse the existing admitted launch and send helpers.

## Spec
No findings.
- After `reset-limit M`, `fallback` continues a live Pi build on M (redeem `resume`, send once) or reopens a finished one. It doesn't re-mark M from the older error.
- A limit error newer than the reset still marks M and falls back as before.
- An error it can't date refuses with a message instead of guessing.
- One line in `models.md`.

## Risk
- Minor: `reset-limit` now leaves an expired entry with `reset_at` in `limited.json` instead of deleting it. `limits()` drops expired entries, so go-state and recheck see the same active set. No other repo reads the file.
- Not exercised live: no real quota was exhausted. The Herdr `status_ms` and Pi `timestamp` shapes were confirmed read-only.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/0/1. Verdict: publish.
