## Summary

```text
launch.py fallback <ticket>
  guard() -> live Pi, stopped/error, no report, no hold/stop/park
  model_fallback.screen() + refusal() -> verify current model + provider 429/limit error on visible screen
  model_fallback.update() -> lock & atomically write ${XDG_STATE_HOME:-~/.local/state}/dispatch/limited.json
  model_fallback.choose() -> next listed unlimited model from .../dispatch/fallback (or print one docket question)
  hc send /model <target> -> confirm exact model -> record Fallback + Fallback model in loop.md
  if Bifrost present: hc send /bifrost pin -> confirm exact model + Bifrost · pinned
  hc send continuation in the same session

launch.py prepare / start (no explicit --model)
  default_model() -> single hook for sk-hsb merge
  if marked limited in limited.json -> model_fallback.choose() first listed unlimited model
  explicit --model always wins; launch.py reset-limit <provider/model> clears a mark
```

- Added `skills/dispatch/scripts/model_fallback.py` for host-local fallback list (`fallback`), limit marks (`limited.json` + `limited.lock`), reset-time parsing/expiry, and Pi visible-screen evidence checks.
- Updated `skills/dispatch/scripts/launch.py` (`default_model()`, `launch_model()`, `fallback`, `reset-limit`) and `skills/dispatch/scripts/loop_record.py` (overlay `Fallback model:` onto `Model`).
- Updated `skills/dispatch/models.md`, `skills/dispatch/launch.md`, and `skills/dispatch/SKILL.md` so the fixed Astra-to-Opus step becomes the ordered fallback list.
- Commits on `feat/sk-vce-model-fallback` (HEAD `d15f05f407ed792e4253f4f3b934219b18c2fdc2`): `8f76d84`, `d06e921`, `d15f05f`.

## Evidence

Nothing interactive to try directly; this is a coordinator CLI and dispatch-doc change verified with fake `pi`, `hc`, and `docket` harnesses under temp `HOME`/`XDG_STATE_HOME`.

- **Before:** `launch.py fallback demo-1` exited 2 (`invalid choice: 'fallback'`), and new launches always used `brief-template.md` line 1 regardless of usage limits.
- **After:**
  - `skills/dispatch/scripts/test_launch.py` (8 new fallback tests): same-session `/model` + `/bifrost pin` switch on real 429/usage-limit evidence, loop recording (`Usage limit`, `Fallback`, `Fallback model`), quoted/stale/held/unconfirmed refusals, skipping unlisted models with warning, new launch picking first unlimited model, expiry and `reset-limit`, explicit `--model` override, and proposing one `docket question new` when all listed models are limited.
  - `skills/dispatch/scripts/test_loop_record.py`: `Fallback model:` overlays `Model` alongside `Restart model:`.
  - Concurrency probe (8 threads updating `limited.json` via `model_fallback.update()` under `limited.lock`): `concurrency proof OK: 8 models preserved`.
- **Recorded gates at HEAD `d15f05f407ed792e4253f4f3b934219b18c2fdc2`:**
  - Command: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vce --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts')`
  - Result: `check_gate sk-vce: ok`, `gates feat/sk-vce-model-fallback: ok` (`68 skills, always-on ~2469/2500 tokens, 0 errors`; `Ran 479 tests in 324.985s OK`).

## Merge Danger

**Door:** two-way

**Blast Radius:** low

- Host-local state lives in separate untracked files (`${XDG_STATE_HOME:-~/.local/state}/dispatch/fallback` and `limited.json`), avoiding conflict with `sk-hsb`'s default-model file. `launch.py:default_model()` is isolated as one 2-line function for rewiring at merge.
- No test terminals were started; no real state directory, `~/.pi`, or docket records were modified.

## Review notes

Reviewed `e53e604759d56eb01a230d13b9f380a1fed5c008...HEAD` across all three axes:

- **Standards:**
  - *Important (fixed in `d15f05f`):* `model_fallback.py:refusal()` used `LIMIT.match(match[1])`, which would miss provider-prefixed errors like `Error: OpenAI API returned 429: ...`. Changed to `LIMIT.search(match[1])` and added test coverage.
  - *Important (fixed in `d15f05f`):* `launch.py:guard()` indexed `holds[t]['waits_on']` directly instead of validating `isinstance(holds[t], dict)`. Fixed to fail closed with `held or unreadable holds`.
  - *Minor:* No narration comments; `LIFECYCLE` covers `fallback` transitions; `timestamp()` normalizes fractional seconds for Python 3.9 `fromisoformat()`.
  - *Declined to judge:* None.
- **Spec:**
  - All `sk-vce` requirements and brief decisions met: ordered fallback list, `limited.json` marks with reset-time expiry and `reset-limit`, same-session `/model` + `/bifrost pin` with exact-model verification, loop recording, hold/park/stop override, unlisted-model warning, single proposed `docket question new` when all listed models are limited, and `models.md`/`launch.md`/`SKILL.md` updates.
  - *Declined to judge:* Rewiring `default_model()` to `sk-hsb`'s setting (deferred to coordinator merge per brief).
- **Risk:**
  - *Minor (fixed in `d15f05f`):* `model_fallback.py:screen()` required `Bifrost · <state>` to occupy its own line; real Pi status bars can combine extension statuses on one line (`jev: ...  Bifrost · pinned`). Updated token parsing and compact-screen detection while still rejecting `Bifrost · pinned (example)`.
  - *Safety fact (proven):* Concurrent cross-repo updates to `limited.json` serialize on `limited.lock` and replace atomically (verified with 8 concurrent subprocesses preserving all 8 entries). `loop.md` never duplicates `- Model:`.
  - *Declined to judge:* None.
- **Unverified:**
  - Python 3.9 runtime execution: `uv run --python 3.9 --no-project` could not run because Python 3.9 is not installed locally and uv downloads are disabled (`python3` 3.13 passed all 479 tests; code was manually audited for 3.9 compatibility).
  - Live end-to-end provider 429 and Bifrost `/bifrost pin` against a real Pi session (verified with fake `pi`/`hc`/`docket` harnesses per brief).
