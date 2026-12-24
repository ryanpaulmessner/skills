# Brief: sk-xr6.84

## This build
- Ticket: sk-xr6.84
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.84-gate-timing on feat/sk-xr6.84-gate-timing
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.84-gate-timing
- Base: b3abcea2e551ca3495e7aa9ae1171699e0a481aa
- Report: ~/dev/utils/skills/builds/sk-xr6.84/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Passing gates keep their timing lines, so docket can see where gate time goes. Docket's gate prints `gate: <step> Ns` per step and `gate: total Ns (including slot wait)`; `closeout.py` keeps a gate's captured output only when it fails (`gate-fail-N.log`), so passing runs lose the timing. Raised by the docket coordinator from docket-nwi.51 on 2026-12-22.


## Read first
- `docket show sk-xr6.84` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `run_gate`, `run_gates`, `gate_log`, `gate_check`, `gate_record` (~1421), `require_gates` (~1450), and where `gates.json` is written and read.
- `.claude/skills/verify-merge-approval/SKILL.md` (the `verify-merge-approval` skill): `gates.json` is part of the merge-approval contract.
- `skills/dispatch/closeout.md` → gates.


## Tickets
sk-xr6.84

## Skills
- Use `tdd` at the `closeout.py gate` CLI seam with a gate command that prints timing lines among other output.
- First test red: a passing gate printing `gate: build 12s` and `gate: total 30s (including slot wait)` leaves no trace of them in `gates.json`.
- Run the `verify-merge-approval` skill's check before committing.


## Decisions already made
- On a pass, keep only lines matching `^gate: ` from the gate's captured stdout and stderr, in order, in `gates.json` under that gate command's entry (for example a `timing` list). Everything else is still dropped on a pass. Failure logs are unchanged.
- Readers of `gates.json` (`require_gates`, `approved`, docket) must accept records with and without the new field; don't change how gates are matched or approved.
- One sentence in `closeout.md` saying where the lines are kept.


## Scope and boundaries
- **Allowed:** `closeout.py` gate recording, `test_closeout.py`, `closeout.md`, the verify-merge-approval check if the record shape it models changes.
- **Off limits:** docket, the gate runner's timing and admission logic (sk-xr6.82, queued to publish, changes `run_gate`'s capture: keep your change to what is recorded after a run, and expect a small merge).
- **Sibling work:** sk-xr6.83 (docs, `closeout.md` checks failed) is building; queued publishes (sk-xr6.75, .80, .81, .78, .26, .82, .74) land on main while you work.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: a passing gate keeps exactly its `gate: ` lines in `gates.json`; a gate with none records an empty list or no field; a failing gate still writes its full log; existing records without the field still pass `require_gates` and `approved`.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.84 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.84-gate-timing. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
