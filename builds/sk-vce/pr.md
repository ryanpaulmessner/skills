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
- Merged with main after PR #160 (Neon default): models.md keeps the fallback-list rules plus the Neon default on hosts without Anthropic; from Neon the default list moves to Astra first. Merged with PR #163 (sk-hsb) too: one model path for new builds — explicit `--model` wins; else the host default (`launch.py model set` file, else brief-template line 1); if that is marked limited, the first listed unlimited fallback. sk-hsb's `model show|set` tests and this PR's fallback tests run together (fix rounds 1 and 2).
- Not verified live: a real provider 429 and `/bifrost pin` against a running Pi session (fake harnesses only). The detector matches Pi's real on-screen form `Error: Codex error: The usage limit has been reached`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
