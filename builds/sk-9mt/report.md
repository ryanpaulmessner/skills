# Report: sk-9mt

## What changed
- `skills/dispatch/scripts/launch.py`:
  - Added `earlier_attempt(row, name, ticket, tree)` to recognize a finished terminal as an earlier attempt of the same build only when `hc ls` and `hc get <address> --json` both confirm `state == 'finished'`, matching `name`, matching resolved absolute `cwd == tree`, `labels['ticket'] == ticket`, `labels.get('role') != 'issue-chat'`, and `labels.get('scratch') != '1'`. Fails closed (`False`) on any `hc get` error or mismatch.
  - Updated `available()` to skip matching finished earlier attempts instead of raising `name in use` (since `hc run --name` only requires uniqueness among live terminals). Live terminals and terminals with a different cwd, ticket label, `role=issue-chat`, or `scratch=1` still raise `name in use`.
- `skills/dispatch/scripts/closeout.py`:
  - Updated `terminals(a)` in `retire` to discover finished earlier attempts via `LAUNCH['earlier_attempt'](row, a.name, a.ticket, a.tree)` and their non-`issue-chat` children alongside the recorded `a.terminal`, while preserving the orphaned-children check for `a.terminal` and leaving live or unrelated terminals untouched.
- `skills/dispatch/scripts/test_launch.py`:
  - Added `test_restart_after_two_failed_attempts` and `test_restart_refuses_unrelated_same_name_terminal`.
- `skills/dispatch/scripts/test_closeout.py`:
  - Added `test_retire_removes_earlier_attempts_only`.

## Evidence
- **TDD RED**:
  - `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_restart_after_two_failed_attempts` -> FAILED (`AssertionError: 2 != 0 : launch: name in use: demo-build`).
  - `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_retire_removes_earlier_attempts_only` -> FAILED (`AssertionError: 'remove_terminals t3: ok removed t1c t1 t2 t3' not found in [..., 'remove_terminals t3: ok removed t3', ...]`).
- **TDD GREEN**:
  - `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_restart_after_two_failed_attempts test_launch.LaunchTest.test_restart_refuses_unrelated_same_name_terminal` -> `Ran 2 tests in 2.911s — OK`.
  - `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_retire_removes_earlier_attempts_only test_closeout.CloseoutTest.test_retire test_closeout.CloseoutTest.test_wrong_terminal test_closeout.CloseoutTest.test_live_child` -> `Ran 4 tests in 3.863s — OK`.
- **Not verified**: Live Herdr terminal restart/retire against real `hc` (verified with fake `hc` per brief; `hc run --help` confirmed `--name` uniqueness is among live terminals only, and `hc rm --help` confirmed `hc rm` removes finished terminals). No test sessions were started.

## Review findings
Reviewed diff `16d8a74aa2f3d92f2095fe7b4a7c81a0a2ce08ae...4217b65f674f8c79fa6ddce66ab7d3d86671bb9c` sequentially across all three axes:
- **Standards**: 0 findings (fixed: 0, open: 0). Ownership helper is shared between `launch.py` and `closeout.py` via `LAUNCH`, Python 3.9+ compatible, no comments/suppressions added. Verdict: Ready.
- **Spec**: 0 findings (fixed: 0, open: 0). Matches `sk-9mt` and brief decisions (name + worktree cwd + `ticket=` label together; live and unrelated terminals refused in `available()` and left untouched in `retire`; edits confined to `launch.py`, `closeout.py` retire, and tests). Verdict: Ready.
- **Risk**: 0 confirmed risks (fixed: 0, open: 0). Safety fact: `earlier_attempt` fails closed on any `hc get` error or attribute mismatch, and `remove_terminals` only calls `hc kill` on recorded `a.terminal` when live. Verdict: Ready.

## Remaining work
None.

## Commit SHA
- `4217b65f674f8c79fa6ddce66ab7d3d86671bb9c` (`fix(dispatch): recognize earlier finished attempts in restart and retire (sk-9mt)`)

## Final gates
Recorded at HEAD `4217b65f674f8c79fa6ddce66ab7d3d86671bb9c` via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-9mt --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```text
check_gate sk-9mt: ok
gates fix/sk-9mt-restart-attempts: ok
```
Individual gate results recorded in `~/dev/utils/skills/builds/sk-9mt/gates.json`:
- `python3 scripts/check.py` -> exit 0 (`68 skills, always-on ~2469/2500 tokens, 0 errors`)
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` -> exit 0
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` -> exit 0
