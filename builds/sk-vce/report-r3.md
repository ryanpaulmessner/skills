## Summary

```text
launch.py (merged origin/main 959db43 / PR #163 sk-hsb)
  explicit --model -> wins
  else launch_model(ticket, header)
    preferred <- default_model(header)   # ${XDG_STATE_HOME:-~/.local/state}/dispatch/model, else brief-template.md line 1
    if preferred in limited.json         # active (unexpired) limit mark
      return fallback.choose(...)        # first listed unlimited model on .../dispatch/fallback
    return preferred
```

- Merged `origin/main` (`959db43`, including `sk-hsb`) into `feat/sk-vce-model-fallback` (HEAD `849db5de4c714d2c2585af111e9b4b0fcc5d5dc0`).
- Reconciled `skills/dispatch/scripts/launch.py` into one `default_model(header=None)` path shared by `model show|set`, `prepare`, and `start`, keeping `launch.py model show|set`, `fallback`, and `reset-limit`.
- Updated `skills/dispatch/scripts/test_launch.py` to use `sk-hsb`'s isolated `XDG_STATE_HOME=self.root/'state'` and test `model set` → limit → fallback → `reset-limit` as well as resolved `model show` expiry + explicit `--model` pin.
- Reconciled `skills/dispatch/models.md` and `skills/dispatch/launch.md` to cover both `model show|set` (host default) and the ordered fallback list (usage limits, Neon → Astra → Opus) without duplication.

## Evidence

Nothing interactive to try directly; coordinator CLI and dispatch-doc merge verified with fake `pi`, `hc`, and `docket` harnesses under isolated `HOME`/`XDG_STATE_HOME`.

- **Before:** Merge conflicts with `origin/main` (`959db43`, `sk-hsb`) in `launch.py`, `test_launch.py`, `models.md`, and `launch.md`.
- **After (`849db5de4c714d2c2585af111e9b4b0fcc5d5dc0`):**
  - Focused `test_launch.py -k fallback -k model`: 12/12 OK on system Python 3 (13.579s) and 12/12 OK on Python 3.9 (10.379s).
- **Recorded gates at HEAD `849db5de4c714d2c2585af111e9b4b0fcc5d5dc0`:**
  - Command: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vce --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'nice -n 19 env UV_PYTHON_PREFERENCE=managed uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')`
  - Result: `check_gate sk-vce: ok`, `gates feat/sk-vce-model-fallback: ok`.

## Merge Danger

**Door:** two-way

**Blast Radius:** low

- Single `default_model(header=None)` source of truth; separate state files (`model`, `fallback`, `limited.json`) under `${XDG_STATE_HOME:-~/.local/state}/dispatch/`.

## Review notes

- **Standards:** Single `default_model` path with no duplicate helpers; clean doc wording without repetition.
- **Spec:** Explicit `--model` wins, else host default (`sk-hsb` state file or template line 1), else first listed unlimited fallback when marked limited; `model show|set`, `fallback`, `reset-limit`, and Neon → Astra → Opus wording all preserved.
- **Risk:** All `sk-hsb` and `sk-vce` unit tests pass on both system Python 3 and Python 3.9.
- **Unverified:** Live end-to-end provider 429 and Bifrost `/bifrost pin` against a real Pi session (verified with fakes per brief).
