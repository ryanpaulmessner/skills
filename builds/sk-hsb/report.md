## Summary

Adds `launch.py model [show|set <provider/model>]` so the host default build model lives in one untracked file (`${XDG_STATE_HOME:-~/.local/state}/dispatch/model`) instead of editing `skills/dispatch/brief-template.md`.

```
launch.py model set <provider/model>  ──▶ checks `pi --list-models` ──▶ atomic write to $XDG_STATE_HOME/dispatch/model
launch.py model [show]                ──▶ prints Default + live builds from `hc ls --json` / `hc get <addr> --json`
launch.py go / prepare (no --model)   ──▶ reads $XDG_STATE_HOME/dispatch/model, else brief-template.md line 1
launch.py go / prepare (--model X)    ──▶ explicit --model still wins
```

- **Live builds source and limits:** `launch.py model show` reads live terminals from `hc ls --json`, fetches each terminal's `labels` and launch `argv` via `hc get <addr> --json` (excluding `role=issue-chat`, `scratch=1`, non-ticket terminals, finished terminals, and any terminal that vanishes with exit 3 mid-scan), and prints the `--model` argument passed to `pi` at launch (`ticket terminal launch-model`). Because this reads launch `argv`, a later same-session `/model` switch is not reflected; `models.md` documents this limit.
- **Docs updated:** `skills/dispatch/models.md` points limit switching and reset restoration at `launch.py model set` / `model show` while keeping same-session `/model` switches, the up-front Opus complex-slice rule, and the stuck-review Fable rule unchanged. `skills/dispatch/launch.md` and `skills/dispatch/SKILL.md` mark `--model` optional and reference `launch.py model show`.

Tickets: sk-hsb

Commit: `08cad8eeeaf3c09672b00ce07c1cd39a02cca221` (`sk-hsb: add launch.py model show/set host default`)

## Evidence

No UI or browser preview (`Design: None`); CLI-only change verified with unit tests, Python 3.9 checks, and live read-only `hc` inspection.

- **Before:** Default model was hard-coded on line 1 of `skills/dispatch/brief-template.md`; `launch.py model` exited 2 (`invalid choice: 'model'`).
- **After:**
  - `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py` — `Ran 100 tests in 72.572s, OK` (covers `model set` persisting and pinning next `launch.py go` + recording `- Model:` in `loop.md`, refusal of unlisted models with sorted available names while preserving the prior default, explicit `--model` override winning, `model show` / bare `model` listing live builds while skipping `issue-chat`/`scratch=1`/finished/vanished terminals, fallback to `brief-template.md` when state file is absent, and rejection of corrupt state files).
  - `UV_PYTHON_PREFERENCE=managed uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k test_model -k test_go -k test_set_model -k test_invalid_state` — `Ran 8 tests in 3.159s, OK`.
  - `UV_PYTHON_PREFERENCE=managed uv run --python 3.9 --no-project python -m unittest discover -s scripts` — `Ran 7 tests in 0.303s, OK`.
  - Read-only live probe against real `hc` from `/tmp` without `HC_TERMINAL_ID` and with temp `XDG_STATE_HOME`: `launch.py model show` printed `Default: openai-codex/gpt-6.3-astra` and live builds without creating any state directory.
  - Direct gate run at `08cad8eeeaf3c09672b00ce07c1cd39a02cca221`:
    - `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`
    - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → `Ran 474 tests in 313.002s, OK`
  - Recorded gate command at HEAD `08cad8eeeaf3c09672b00ce07c1cd39a02cca221`:
    - `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-hsb --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts')` → `check_gate sk-hsb: ok`, `gates feat/sk-hsb-build-model: ok`.

## Merge Danger

**Door:** Two-way

Reverting restores reading `brief-template.md` line 1 directly and leaves any untracked `${XDG_STATE_HOME}/dispatch/model` file unused.

**Blast Radius:** Low

Only `skills/dispatch` launch defaults and docs change; explicit `--model` pins, `restart --model`, Opus complex-slice rules, Fable stuck-review rules, and `sk-aie` are untouched.

## Review notes

Reviewed `git diff e53e604759d56eb01a230d13b9f380a1fed5c008...08cad8eeeaf3c09672b00ce07c1cd39a02cca221` sequentially across Standards, Spec, and Risk in this session.

- **Standards:** Ready. Python 3.9+ compatible (no 3.10+ syntax), `scripts/check.py` passes (2469/2500 always-on tokens, 0 errors), no stateful machine needed for stateless CLI read/write, single concise comment in `show_models()` documents the external `hc` argv contract. Declined to judge: existing `prepare()`/`check_provider()` structure outside the diff.
- **Spec:** Ready. Covers host-local untracked default under `${XDG_STATE_HOME:-~/.local/state}/dispatch/model`, fallback to `brief-template.md` line 1, `launch.py model [show|set <provider/model>]`, exact validation against `pi --list-models` with available names on refusal, live build listing with explicit launch-pin limit, explicit `--model` precedence, and `models.md`/`launch.md`/`SKILL.md` updates. Leaves Opus/Fable rules and `sk-aie` untouched. Declined to judge: tracking post-launch `/model` switches inside running Pi sessions (out of scope).
- **Risk:** Ready.
  - **Safety fact (Proof level 4/5):** When `${XDG_STATE_HOME}/dispatch/model` is unset, `launch.py` resolves the identical house default from `brief-template.md` line 1; `set_model()` parses the `provider model` header dynamically (tolerating leading warnings), rejects unlisted/empty output without writing, and writes atomically via `TemporaryDirectory` + `replace()`; `launch.py model` exits before `main_checkout`/`HC_TERMINAL_ID` guards so it works from any directory. Proven by running `launch.py model show` against live `hc` from `/tmp` without `HC_TERMINAL_ID` and running refusal/warning/atomic-write assertions against a fake `pi` in a temp dir.
  - **Cleared risks:** Mid-scan vanished terminals (`hc get` exit 3) are skipped instead of aborting `model show`; malformed state files fail loudly with a recovery hint; test suite isolates `XDG_STATE_HOME` so real host state is never touched.
- **Unverified / notes:** Full 474-test `skills/dispatch/scripts` suite ran on system `python3` (474/474 OK); the Python 3.9 run covered the 8 targeted `launch.py` model/go tests and all 7 `scripts` tests (all OK). No scratch terminals were started by this build.
