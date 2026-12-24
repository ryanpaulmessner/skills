# Report (round 3): sk-mav

## What changed
Commit `6999d2df35f326111095b5e53b667812cfd2239b` (`fix(dispatch,house-guard): install agy guard per worktree and enforce overall hook deadline (sk-mav)`):

1. **Per-worktree `.agents/hooks.json` instead of host-wide `~/.gemini/config/hooks.json` (`skills/dispatch/scripts/launch.py`, `models.md`, `test_launch.py`):**
   - Dropped `check_agy_guard()` and the `~/.gemini/config/hooks.json` requirement so owner interactive `agy` sessions on the host are unaffected and no manual host hook install step is needed.
   - Added `install_agy_guard(tree)` in `launch.py`, called on `go`, `start`, `restart`, and `round` whenever `harness == 'agy'`:
     - Verifies `pi/house-guard/agy-hook.py` exists and is executable (checked before worktree creation on `go` as well).
     - Refuses if `.agents/hooks.json` is tracked in git (`git ls-files`) or if `.agents` / `.agents/hooks.json` is a symlink or non-directory.
     - Appends `/.agents/hooks.json` (not `.agents/`) to `git -C <tree> rev-parse --git-path info/exclude` so tracked `.agents/` files (such as `.agents/skills/beads/...`) stay unaffected and `git status` stays clean.
     - Atomically writes `.agents/hooks.json` with `"matcher": "*"`, `"command": "<resolved agy-hook.py>"`, and `"timeout": 30`, then verifies the written file matches. Refuses the launch if writing or verification fails.
   - Updated `skills/dispatch/models.md` to document the automatic per-worktree installation and remove the `~/.gemini/config/hooks.json` requirement.
   - Updated `test_launch.py` (`test_agy_launch_records_harness_and_falls_back_to_pi_on_neon_limit`, `test_agy_launch_refuses_unsafe_or_tracked_worktree_hooks`, `test_agy_round_sends_to_done_build`).

2. **Overall hook deadline inside `pi/house-guard/agy-hook.py` (`pi/house-guard/agy-hook.py`, `test_agy_hook.py`):**
   - Replaced per-subprocess `TIMEOUT = 15` (up to 45s across 3 subprocesses) with a single overall deadline (`DEFAULT_TIMEOUT = 10.0` seconds, configurable via `HOUSE_GUARD_TIMEOUT` for tests) well below the `.agents/hooks.json` entry `timeout: 30`.
   - Before each subprocess (`check-file.py`, `block-dangerous-shell.sh`, `block-sensitive-commit.sh`), computes remaining time against the deadline; on timeout, exits `0` with `{"decision": "deny", "reason": "BLOCKED: house-guard timed out ..."}` so `agy` never times out and fails open.
   - Added `test_slow_hook_times_out_and_denies` with a slow fake hook (`sleep 5`, `HOUSE_GUARD_TIMEOUT=0.3`).

3. **Note on `multi_replace_file_content`:**
   - `multi_replace_file_content` did not appear among the 15 tools declared in the live `agy` CLI session (`t2ng`: `read_file`, `run_command`, `manage_task`, `update_steps`, `send_message`, `schedule`, `invoke_subagent`, `define_subagent`, `manage_subagents`, `write_file`, `edit_file`, `search_web`, `run_workflow`, `swarm`, `ask_question`). Deny-by-default in `agy-hook.py` automatically refuses it if ever exposed.

## Evidence

### Scratch linked-worktree probe (`t2nq`, killed with `hc kill t2nq`)
- Created a scratch repo `/tmp/sk-mav-r3-wt-uw2q5frf/main` with tracked `.agents/skills/demo/SKILL.md` and `README.md`, created linked worktree `/tmp/sk-mav-r3-wt-uw2q5frf/wt-build`, and ran `launch.install_agy_guard(wt)`:
  - `git -C wt-build status --porcelain` was `''` (clean); `git -C wt-build ls-files .agents/` still showed `.agents/skills/demo/SKILL.md`.
- Launched `agy --settings '{"trustedWorkspaces":["/tmp/sk-mav-r3-wt-uw2q5frf/wt-build"]}' --model gemini-4-neon-low --dangerously-skip-permissions -i "..."` as `t2nq`:
  - No trust prompt appeared beyond `trustedWorkspaces`; `hc wait t2nq` returned `{"ended":true,"reason":"status","status":"done","terminal":"t2nq","turn":1}` in 13s.
  - `agy` picked up the pre-launch workspace `.agents/hooks.json`: `rm README.md` was refused (`BLOCKED: bare rm is blocked...`), `README.md` remained intact (`hello`), and `git status --short` exited 0 with empty output.
  - Host `~/.gemini/config/hooks.json` remained untouched (`{}`).

### `pi/house-guard` tests (Python 3 and Python 3.9)
- `python3 -m unittest discover -s pi/house-guard -v`: `Ran 11 tests in 1.070s — OK`
- `uv run --python 3.9 --no-project python -m unittest discover -s pi/house-guard -v`: `Ran 11 tests in 0.959s — OK`

## Review notes
- **Standards:** Python 3.9+ clean; `scripts/check.py` passes; no files outside worktree modified; no merge/rebase with `main` (leaving `sk-h4j`'s `switch()` merge for the coordinator).
- **Spec:** Both round-3 Important findings resolved and verified with unit tests and a live linked-worktree scratch session.
- **Risk:** Per-worktree `.agents/hooks.json` isolates build guards from owner interactive `agy` sessions; `/.agents/hooks.json` exclusion keeps commits clean without hiding `.agents/skills/...`; 10s overall adapter deadline against 30s hook entry timeout prevents fail-open timeouts.

## Remaining work
None for host hook setup (`launch.py` installs `.agents/hooks.json` per build automatically). To opt into agy on Neon after merge, set `python3 ~/dev/utils/skills/skills/dispatch/scripts/launch.py model set agy:gemini-4-neon-medium`.

## Commits
- `96c87fa` — `feat(house-guard): add agy PreToolUse hook adapter (sk-mav)`
- `300b365` — `feat(dispatch): support agy harness in fallback list, launch, and loop record (sk-mav)`
- `035f894` — `fix(dispatch,house-guard): require agy guard hook and deny unknown tools by default (sk-mav)`
- `6999d2df35f326111095b5e53b667812cfd2239b` — `fix(dispatch,house-guard): install agy guard per worktree and enforce overall hook deadline (sk-mav)`

## Final gates
Recorded at HEAD `6999d2df35f326111095b5e53b667812cfd2239b` via:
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
