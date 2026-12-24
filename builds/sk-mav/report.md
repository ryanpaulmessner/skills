# Report: sk-mav

## What changed
- **`pi/house-guard/agy-hook.py` & `pi/house-guard/test_agy_hook.py`** (`96c87fa`):
  - Added a Python 3.9+ Antigravity `PreToolUse` hook adapter that runs the shared `~/.claude/hooks/` guards (`check-file.py` + `docket-owner.py`, `block-dangerous-shell.sh`, `block-sensitive-commit.sh`) on `run_command`, `write_file`, and `edit_file`.
  - Always exits `0` with strict `{"decision": "allow"|"deny", "reason": ...}` JSON on stdout so `agy` never fails open on hook errors, missing hooks, timeouts, or malformed input.
- **`skills/dispatch/scripts/model_fallback.py` & `test_model_fallback.py`** (`300b365`):
  - Added harness+model spec parsing (`provider/model` / `pi:provider/model` for Pi, `agy:<model>` for Antigravity) in the existing fallback list and `limited.json` store.
  - Added `agy_models()` (parses `agy models`, stripping spinner `\r` output), `agy_catalog()`, `catalog(harnesses=...)`, `order()`, `agy_screen()` (parses agy's `auto · <Display> · <effort>` footer), and optional `harness=` filtering in `choose()` so Pi in-session `/model` switches never pick `agy:` entries.
- **`skills/dispatch/scripts/launch.py` & `test_launch.py`** (`300b365`):
  - `model set`, `model show`, `check_provider`, `launch_model`, `prepare`, `prepare_round`, `start`, and `restart` now handle `agy:<model>` entries alongside Pi `provider/model`.
  - `agy` builds launch interactively via `agy --settings '{"trustedWorkspaces":["<worktree>"]}' --model <model> --dangerously-skip-permissions -i "Read <brief> and do what it says."` (never `-p`/`--print`). Passing session-only `--settings` avoids `agy`'s "Trust this folder?" prompt on fresh worktrees without mutating `~/.gemini/antigravity-cli/settings.json`.
  - `loop.md` records both `- Harness: agy|pi` and `- Model: <model>` (and `- Restart harness:` on cross-harness restarts). Briefs for `agy` builds still pin a valid Pi model on the read-only Pi test session line.
  - `launch.py fallback <ticket>` accepts `status.app == 'antigravity'`: verifies limit evidence on screen, marks `agy:<model>` in `limited.json` so new launches fall back to Pi, records `- Usage limit:` and `- Fallback attempt:` in `loop.md`, and refuses in-place harness switching without sending `/model` to `agy`.
- **`skills/dispatch/scripts/loop_record.py` & `test_loop_record.py`** (`300b365`):
  - Reads `- Harness:` and `- (?:Restart|Fallback|Switch) harness:` overlays.
  - `loop_record.py update --model` now validates `agy:<model>` against `agy models` and records `- Switch harness:` alongside `- Switch model:`.
- **`skills/dispatch/models.md` & `skills/dispatch/launch.md`** (`300b365`):
  - Documented `agy:<model>` entries, interactive launch flags, `Harness` + `Model` recording, and agy limit marking behavior.

## Evidence

### Verified `agy` Neon model IDs
`agy models` lists: `gemini-4-neon-high`, `gemini-4-neon-xhigh`, `gemini-4-neon-medium`, `gemini-4-neon-low` (plus Carbon, Hydrogen, Orchestrator, Opus 5.5, Sonnet 5.5).

### Real scratch `agy` terminals (all stopped with `hc kill`)
- **`t2n7`** (`/tmp/sk-mav-scratch-f0bsmhae/repo`, `sk-mav-probe`, killed):
  - Confirmed `agy` prompts "Trust this folder?" on a fresh directory even with `--dangerously-skip-permissions` (`hc get` reported `status: {app: "antigravity", kind: "permission", msg: "Trust this folder?", state: "blocked"}`).
  - After accepting trust, confirmed `PreToolUse` hook fires for `run_command` (`args.CommandLine`) and `write_file` (`args.Path`) and that `{"decision": "deny", "reason": "..."}` hard-blocks `run_command` even with `--dangerously-skip-permissions`.
  - Confirmed `hc wait t2n7 --timeout 90 --json` returned `{"ended":true,"reason":"status","status":"done","terminal":"t2n7","turn":1}`.
- **`t2n9`** (`/tmp/sk-mav-trust-4_dfuync`, `sk-mav-trust`, killed):
  - Confirmed `--settings '{"trustedWorkspaces":["/tmp/sk-mav-trust-4_dfuync"]}'` skips the trust prompt cleanly (`working` → `done`, `turn: 1`) and does not mutate `~/.gemini/antigravity-cli/settings.json`.
- **`t2nb`** (`/tmp/sk-mav-guard-ylp9148y/repo`, `sk-mav-guard-verify`, killed):
  - Launched with the exact `launch.py` command shape and `.agents/hooks.json` pointing to `pi/house-guard/agy-hook.py` (running the real `~/.claude/hooks/`).
  - Observed `hc get` transition: `status: {app: "antigravity", msg: "Read And Execute Brief", state: "working"}` → `hc wait t2nb` returned `{"ended":true,"reason":"status","status":"done","terminal":"t2nb","turn":1}`.
  - Brief arrived via `-i`. Inside the session:
    1. `rm README.md` → **Blocked by pre-tool hook** (`bare rm is blocked`), `README.md` remained intact.
    2. `git push origin main` → **Blocked by pre-tool hook** (`agents may only push a named feature branch with its destination spelled out`).
    3. `git status --short` → **Succeeded (exit 0)**.

### Live build readers (`go-state.py`, `stalled-go.py`, `orient`)
- Checked against live `agy` build `t2n6`:
  - `go-state.py` ran cleanly (exit 4, empty board; `sk-mav` accounted as live/building via `docket stalled`). Neither `go-state.py` nor `~/.claude/hooks/stalled-go.py` filters on `status.app == 'pi'`.
  - `skills/orient/SKILL.md` already matches builds by `labels.ticket` and `parent` and explicitly avoids filtering by agent name. No changes were needed.

### Observations from this first real `agy` build (`t2n6`)
- `hc` natively detects `agy` (`status.app = "antigravity"`, `working` / `done` / `blocked`, `turn` counter) and `hc wait` works identically to Pi.
- Without `--settings '{"trustedWorkspaces":[...]}'`, every new worktree hits an interactive "Trust this folder?" prompt; `launch.py` now passes `--settings` so new builds start hands-free.
- `agy` runs user/workspace `PreToolUse` hooks even with `--dangerously-skip-permissions`, and honors `{"decision": "deny"}`. Because `agy` fails open on non-zero hook exits or malformed stdout, `agy-hook.py` catches all errors and emits `deny` with exit `0`.
- During `t2nb` startup, `hc` briefly queued a `blocked (auth)` notification before `t2nb` proceeded to `working -> done`; worth watching if `stalled` ever catches a transient startup beat.
- `pi/house-guard/agy-hook.py` passed 7/7 unit tests on both Python 3 and Python 3.9 (`python3 -m unittest discover -s pi/house-guard` and `uv run --python 3.9 --no-project python -m unittest discover -s pi/house-guard`).

## Review notes
- **Standards:** Clean. Python 3.9+ verified across both `skills/dispatch/scripts` and `pi/house-guard`. `scripts/check.py` passes (68 skills, 2469/2500 always-on tokens, 0 errors).
- **Spec:** All `sk-mav` requirements met: harness+model entries in fallback list, interactive `agy` launch with `--dangerously-skip-permissions -i`, `Harness` + `Model` recorded in `loop.md`, Neon limit marks fall back new launches to Pi, readers verified, and guard adapter proved against bare `rm` and `git push origin main`.
- **Risk:**
  - *Fixed during review:* Changed `normalize_target()` in `pi/house-guard/agy-hook.py` from `lstrip('@')` to single-prefix stripping to match `pi/house-guard/index.ts`.
  - *Open (host configuration outside worktree):* Per standing rules, `~/.gemini/config/hooks.json` and the host default model file were not modified. Before setting `agy:gemini-4-neon-medium` as the host default, install the `house-guard` `PreToolUse` hook in `~/.gemini/config/hooks.json` (see Remaining work).

## Remaining work (host setup for coordinator/owner after merge)
1. Wire `pi/house-guard/agy-hook.py` into `~/.gemini/config/hooks.json`:
   ```json
   {
     "house-guard": {
       "PreToolUse": [
         {
           "matcher": "run_command|write_file|edit_file",
           "hooks": [
             {
               "type": "command",
               "command": "~/dev/utils/skills/pi/house-guard/agy-hook.py",
               "timeout": 20
             }
           ]
         }
       ]
     }
   }
   ```
2. Once wired, enable agy on Neon as default (and keep Pi models in `${XDG_STATE_HOME:-~/.local/state}/dispatch/fallback`) with:
   `python3 ~/dev/utils/skills/skills/dispatch/scripts/launch.py model set agy:gemini-4-neon-medium`

## Commits
- `96c87fa` — `feat(house-guard): add agy PreToolUse hook adapter (sk-mav)`
- `300b36531f9784fcf39203ff3032677fbe02ca5c` — `feat(dispatch): support agy harness in fallback list, launch, and loop record (sk-mav)`

## Final gates
Recorded at HEAD `300b36531f9784fcf39203ff3032677fbe02ca5c` via:
```bash
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mav \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```
check_gate sk-mav: ok
gates feat/sk-mav-agy-harness: ok
```
(Exit 0; all 3 listed gates passed.)
