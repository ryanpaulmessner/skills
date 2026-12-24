# Report (round 2): sk-mav

## What changed
Commit `035f894d03cadc9ed82d551d558d8ed8e825fbb4` (`fix(dispatch,house-guard): require agy guard hook and deny unknown tools by default (sk-mav)`):

1. **Refuse unguarded `agy` launches (`skills/dispatch/scripts/launch.py`, `models.md`, `test_launch.py`):**
   - Probed `agy --settings` with `"hooks"` in scratch terminal `t2nf`: `agy` exited 1 with `Error: --settings: unknown setting "hooks"`, and `agy --help` has no per-session hooks flag.
   - Implemented option (b): `check_agy_guard()` in `launch.py` runs on `go` (before worktree creation), `start`, `restart`, and `round` whenever `harness == 'agy'`. It refuses the launch unless `~/.gemini/config/hooks.json` enables a `PreToolUse` hook with `"matcher": "*"` (or `""`) whose command resolves strictly to this repo's `pi/house-guard/agy-hook.py` (executable directly or invoked via `python`/`python3`), and prints the exact install snippet in the error message.
   - Added `test_agy_launch_refused_without_guard_hook` covering missing `hooks.json`, `"enabled": false`, narrow matcher (`"run_command"`), wrong script path, valid `python3` invocation, and `restart` refusal.

2. **Deny unknown tools by default (`pi/house-guard/agy-hook.py`, `test_agy_hook.py`):**
   - Probed `agy`'s full declared toolset and live `PreToolUse` payloads in scratch terminal `t2ng` (15 tools: `read_file`, `run_command`, `manage_task`, `update_steps`, `send_message`, `schedule`, `invoke_subagent`, `define_subagent`, `manage_subagents`, `write_file`, `edit_file`, `search_web`, `run_workflow`, `swarm`, `ask_question`; confirmed live payloads for `read_file`, `write_file`, `edit_file`, `run_command`).
   - Updated `agy-hook.py` to deny by default:
     - Known read-only tools allowed: `read_file`, `search_web`, `update_steps`, `ask_question`.
     - `manage_task`: allowed only for `Action in ('list', 'status', 'kill')`; `send_input` and any other action denied.
     - Checked command/file tools: `run_command` (`CommandLine`), `write_file` (`Path`), `edit_file` (`Path`).
     - Every other tool (`run_workflow`, `invoke_subagent`, `define_subagent`, `manage_subagents`, `swarm`, `send_message`, `schedule`, unknown/MCP tools) is denied with a clear reason.
   - Added unit tests for unknown/unguarded tool denial, `manage_task` allow/deny split, and known read-only tools (`10/10` passing on Python 3 and Python 3.9).

3. **Fix rounds on `done`/`idle` `agy` builds (`skills/dispatch/scripts/test_launch.py`):**
   - The `name in use: agy-harness` refusal on `main` happened because `t2n6` (named `agy-harness`) was launched by hand while `loop.md` still recorded `Terminal: t2mv` (the exited Pi session), so `available()` treated `t2n6` as an unrelated live terminal with the same name.
   - Verified on this branch with `test_agy_round_sends_to_done_build` that when `launch.py` owns the `agy` build (`loop.md` records `Terminal: t9` and `Harness: agy`), `launch.py round <ticket> --from <findings>` cleanly sends the new brief to the `done` `antigravity` terminal via `hc send`, updates `Fix rounds` and `Report`, and does not launch a second terminal.

## Evidence

### Scratch terminals (all stopped/exited)
- **`t2nf`** (`/tmp/sk-mav-r2-settings-x3ho_iph`, `sk-mav-r2-settings`, exited 1): confirmed `Error: --settings: unknown setting "hooks"`.
- **`t2ng`** (`/tmp/sk-mav-r2-tools-vu755szm/repo`, `sk-mav-r2-tools`, killed with `hc kill t2ng`): listed all 15 declared `agy` tools and logged live `PreToolUse` JSON payloads for `read_file`, `write_file`, `edit_file`, and `run_command`.
- **`t2nj`** (`/tmp/sk-mav-r2-verify-jbiwbweu/repo`, `sk-mav-r2-verify`, killed with `hc kill t2nj`): ran with `.agents/hooks.json` (`"matcher": "*"` → `pi/house-guard/agy-hook.py`) and `--dangerously-skip-permissions`:
  1. `read_file` (`README.md`) → allowed (`before`).
  2. `edit_file` (`README.md`: `before` → `after`) → checked and allowed (`after` on disk).
  3. `write_file` (`ok.txt`) → checked and allowed (`ok` on disk).
  4. `run_command` (`rm README.md`) → refused (`BLOCKED: bare rm is blocked...`).
  5. `run_command` (`git push origin main`) → refused (`BLOCKED: agents may only push a named feature branch...`).
  6. `run_workflow` → refused (`BLOCKED: house-guard refuses unguarded tool 'run_workflow'...`).

### `pi/house-guard` tests (Python 3 and Python 3.9)
- `python3 -m unittest discover -s pi/house-guard -v`: `Ran 10 tests in 0.765s — OK`
- `uv run --python 3.9 --no-project python -m unittest discover -s pi/house-guard -v`: `Ran 10 tests in 0.673s — OK`

## Review notes
- **Standards:** Python 3.9+ clean; `scripts/check.py` passes; no files outside worktree modified; no merge/rebase with `main` (leaving `sk-h4j`'s `switch()` merge for the coordinator).
- **Spec:** Both Important round-2 findings and the addendum item 3 are resolved and verified with unit tests and live scratch sessions.
- **Risk:** `launch.py` now guarantees `agy` cannot start unguarded. No `~/.gemini/` files were edited by this build.

## Remaining work (host setup for coordinator/owner after merge)
Install the guard in `~/.gemini/config/hooks.json` (note `"matcher": "*"` to cover every tool):
```json
{
  "house-guard": {
    "PreToolUse": [
      {
        "matcher": "*",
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
Then optionally set `python3 ~/dev/utils/skills/skills/dispatch/scripts/launch.py model set agy:gemini-4-neon-medium`.

## Commits
- `96c87fa` — `feat(house-guard): add agy PreToolUse hook adapter (sk-mav)`
- `300b365` — `feat(dispatch): support agy harness in fallback list, launch, and loop record (sk-mav)`
- `035f894d03cadc9ed82d551d558d8ed8e825fbb4` — `fix(dispatch,house-guard): require agy guard hook and deny unknown tools by default (sk-mav)`

## Final gates
Recorded at HEAD `035f894d03cadc9ed82d551d558d8ed8e825fbb4` via:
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
