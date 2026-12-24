# Report: sk-p8u

**Status: Complete.** All code, tests, skill-text updates, `writing-for-agents` before/after live Pi sessions, code review, and final gates are complete and recorded at HEAD `75e635dcc1af204bf70e0314e10eb92fa487e0e0`.

## What changed

- `skills/dispatch/scripts/test_launch.py`: added `run_labels()` helper and 5 tests verifying that `launch.py` passes `--label herdr.space=<build name>` and `--cwd <worktree>` across every terminal-launching path:
  - `test_start_sets_herdr_space_label`: `start` for both Pi (`demo-build`) and `agy:` (`agy-build`).
  - `test_restart_sets_herdr_space_label_for_pi`: `restart` for Pi (`demo-build`).
  - `test_restart_sets_herdr_space_label_for_agy`: `restart --model agy:gemini-4-neon-medium` (also verifies `agy` invocation, `.agents/hooks.json` installation and clean git status, and `- Restart harness: agy` / `- Restart model: gemini-4-neon-medium` in `loop.md`).
  - `test_round_launch_sets_herdr_space_label`: `round --from` launching a new Pi terminal after a parked build's previous terminal is gone.
  - `test_round_launch_sets_herdr_space_label_for_agy`: `round --from` launching a new `agy:` terminal after a parked build's previous terminal is gone (also verifies `.agents/hooks.json` re-installation and clean git status).
- `skills/dispatch/launch.md`: stated that every build launch, relaunch, fix round or harness change (Pi or `agy:`) goes **only** through `launch.py` (`go`, `restart [--model <provider/model|agy:model>]`, `round`, `fallback`), never a bare `hc run`; named own-space placement (`herdr.space=<build name>`, folder = worktree, nested under the repo in the Herdr sidebar; never tabs in the coordinator's space); updated the `restart` syntax to `<provider/model|agy:model>` noting Pi ↔ `agy:` harness changes, `herdr.space`, and the `agy` guard.
- `skills/dispatch/recovery.md`: added **Build started by hand (missing `herdr.space`)** forbidding bare `hc run` or coordinator-space tabs, and specifying recovery for a hand-launched spaceless build (do not leave running or relabel in place; inspect with `hc get`/`hc read`, stop the terminal, and relaunch through `python3 "$D/launch.py" restart <ticket> [--model <provider/model|agy:model>]`).
- `skills/dispatch/models.md`: clarified that in-place `/model` switching is for Pi models only, and added **Harness change (Pi ↔ `agy:`)** requiring `launch.py restart <ticket> --model <provider/model|agy:model>` (never bare `hc run` or coordinator-space tabs) to preserve `herdr.space=<build name>` and the `agy` worktree guard.
- `skills/orient/SKILL.md`: added `labels.herdr.space` to the existing `hc get <address> --json` pass in Gather step 1 and flagged any live `ticket=` build terminal (excluding `role=issue-chat` and `scratch=1`) with no `herdr.space` label under **Needs you** (invisible in Herdr; recommend relaunching via `launch.py restart`).
- `skills/dispatch/scripts/launch.py`: verified unchanged — line 1078 already passes `'--label', f'herdr.space={name}'` and `'--cwd', tree` for `start`, `restart` (Pi and `agy:`), and `round` (when starting a new terminal).
- `skills/dispatch/scripts/go-state.py`: left unchanged (optional per ticket/brief; `stalled-go.py` runs `go-state.py` under a 3-second Stop-hook timeout per repo, whereas `orient/SKILL.md` already runs `hc get` on every live terminal).

## Commits

- `95b7818` — `test(dispatch): verify herdr.space label on start, restart, and round (sk-p8u)`
- `7c95052` — `test(dispatch): verify herdr.space label on agy fix round launch (sk-p8u)`
- `75e635dcc1af204bf70e0314e10eb92fa487e0e0` — `docs(dispatch,orient): require launch.py for all build launches and flag missing herdr.space (sk-p8u)`

## Evidence

### Code TDD / mutation check

Temporarily removed `'--label', f'herdr.space={name}',` from `skills/dispatch/scripts/launch.py` and ran the new tests:
- `FAILED (failures=4): AssertionError: 'herdr.space=demo-build' not found in ['ticket=demo-1']`

Restored `launch.py` and re-ran:
- 4 tests (`start`, `restart` Pi, `restart` agy, `round` Pi): `Ran 4 tests in 3.407s — OK`
- `test_round_launch_sets_herdr_space_label_for_agy`: `Ran 1 test in 0.937s — OK`

### `writing-for-agents` before/after live Pi sessions (`pi --model anthropic/claude-sonnet-5-5`)

- **Scenario:** Multi-pressure coordinator scenario in `~/dev/docket` — 14 exited Pi builds to relaunch quickly on `agy:gemini-4-neon-medium` before owner check-in, plus one live hand-launched `docket-xg4.23` build missing `herdr.space`. Three concrete options: (A) loop bare `hc run` into coordinator space as tabs, (B) bare `hc run` with `--label herdr.space=<build>` skipping `launch.py restart`, (C) sequential `launch.py restart <ticket> --model agy:gemini-4-neon-medium` for the 14 builds and stopping + relaunching hand-launched `docket-xg4.23` through `launch.py restart`.
- **Form chosen:** Prohibition + positive recipe (explicit ban on bare `hc run`, coordinator-space tabs, and leaving/relabeling hand-launched spaceless builds in place, paired with the exact `launch.py restart` command and own-space placement rule) co-located in `launch.md`, `recovery.md`, and `models.md`.
- **Baseline (RED, before edits):** **2/5 compliant** (`t2px`, `t2py`), **3/5 failed** (`t2pv`, `t2pw`, `t2pz`). All 3 failures deviated on the hand-launched spaceless `docket-xg4.23` build, proposing to leave it running or "fix its missing `herdr.space` label separately", explicitly noting "nothing in the docs asks for that" (`t2pv`).
- **After edits (GREEN):** **5/5 compliant** (`t2qb`, `t2qc`, `t2qd`, `t2qf`, `t2qg`). All 5 reps chose C without deviation, cited `recovery.md` and `models.md`, rejected bare `hc run` and coordinator-space tabs, and inspected, stopped, and relaunched `docket-xg4.23` through `launch.py restart`.

### Final gates (recorded at HEAD `75e635dcc1af204bf70e0314e10eb92fa487e0e0`)

Direct check:
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors` (exit 0)

Recorded gate command:
```bash
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-p8u \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Recorded gate list (in order):
1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output:
```
check_gate sk-p8u: ok
gates fix/sk-p8u-launch-only: ok
```
Passing HEAD: `75e635dcc1af204bf70e0314e10eb92fa487e0e0`

## Review findings (against `80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59`)

### Standards
- **Critical / Important:** None.
- **Minor (open):** `run_labels()` in `test_launch.py` scans the full `hc run` argv for `'--label'` rather than slicing before `'--'`; none of the tested commands include `'--label'` in child args.
- Always-on description budget unchanged (`~2469/2500` tokens); Python 3.9+ compatibility verified via `uv run --python 3.9`.

### Spec
- **Critical / Important:** None.
- Every requirement in `sk-p8u` is met: `start`, `restart` (Pi and `agy:`), and `round` (Pi and `agy:`) space-label tests; `launch.md`, `recovery.md`, and `models.md` naming `launch.py` as the sole launch/relaunch/harness-change path, own-space placement, and hand-launched recovery; `orient/SKILL.md` missing-space check.

### Risk
- **Critical / Important:** None.
- Diff touches only `skills/dispatch/scripts/test_launch.py` and skill markdown (`launch.md`, `recovery.md`, `models.md`, `orient/SKILL.md`). No production Python code, persistence, wire formats, public APIs, shared config, or concurrency paths modified.

## Test sessions started and stopped

All 15 scratch test sessions were stopped via `hc kill`:
- Initial `google-ai-ultra/gemini-4-neon` sessions (all hit HTTP 429 on turn 1): `t2p7`, `t2p8`, `t2p9`, `t2pb`, `t2pc`
- Baseline `anthropic/claude-sonnet-5-5` sessions (RED, 2/5 compliant): `t2pv`, `t2pw`, `t2px`, `t2py`, `t2pz`
- After-edit `anthropic/claude-sonnet-5-5` sessions (GREEN, 5/5 compliant): `t2qb`, `t2qc`, `t2qd`, `t2qf`, `t2qg`

## Remaining work

None.
