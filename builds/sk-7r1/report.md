# sk-7r1 report

## What changed (commits 8b43368, 23e423d on fix/sk-7r1-agy-limit-detect)
- `launch.py switch` (agy branch) now passes hc's native `status.msg` (state `error`) to `fallback.refusal`, as the Pi branch does.
- `model_fallback.py`:
  - `AGY_QUOTA` accepts "You've reached your … quota limit".
  - `AGY_QUOTA_OPTION` accepts `Add AI credits`, `Wait until quota resets …` and `Keyboard: …`.
  - `reset_time` parses compact `1h54m0s` (it was silently `None`) and `Resets 3:32 PM` (next local occurrence).
- `launch.py restart` without `--model`: `restart_model()` keeps the recorded model unless it's limited, then uses `launch_model` (host default, else first unlimited fallback). It prints the choice to stderr and records `Restart model`. `--model` wins. The function is small, for sk-xr6.3 to repoint.
- `models.md`: one sentence.

## Evidence
Tests written first and seen red, then green (`test_launch.py`):
- native message only (until ≈ +1h54m)
- new screen only (until = next 3:32 PM local)
- quoted new wording not taken
- restart: default used, first fallback used, unlimited model unchanged, `--model` wins, stderr names the choice

Gates at HEAD 23e423d, recorded through closeout.py:
- `python3 scripts/check.py`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (602 OK)
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` (602 OK)

## Review notes
- Standards: followed the data-driven regex style. The Pi path, closeout.py and recheck.py are untouched.
- Spec: all brief criteria are covered.
- Risk: the `AGY_QUOTA` wording is wider but length-bounded, and the existing quote guards are unchanged. The compact-duration regex change also affects Pi errors; the `(?![a-z])` lookahead keeps "5 min" from matching. No wire-format or persistence change; `until` was already a stored field.
- Unverified: the exact menu layout (cursor glyphs) is inferred from the ticket's item list, not a real capture. The menu detection tolerates cursor prefixes.
- Open: none. No test sessions were started.
