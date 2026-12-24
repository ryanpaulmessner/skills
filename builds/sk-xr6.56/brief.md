# Brief: sk-xr6.56

## This build
- Ticket: sk-xr6.56
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.56-fallback-after-design on fix/sk-xr6.56-fallback-after-design
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.56-fallback-after-design
- Base: b70f38a729e906137362430bcf57ffdf4a0b83b3
- Report: ~/dev/utils/skills/builds/sk-xr6.56/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the real build after a design round fails to confirm startup and `launch.py fallback` continues it on another model, its stage log moves on like any other build. Today the fallback logs nothing, because `FACTORY_STEPS` has the `startup fallback` row only for a build at prepare. The log stays at design through publish, Approve, merge and retire, and `review-start` refuses the build.


## Read first
- `docket show sk-xr6.56` in the main checkout.
- `AGENTS.md` in the worktree.
- `.claude/skills/verify-factory-stage-log/SKILL.md`: "Known findings" (finding D), `known-findings.txt` and `replay.py`.
- `skills/dispatch/scripts/launch.py`: `FACTORY_STEPS`, `factory_step`, `fallback` and `start`; commit d727811 (sk-e7g), which added the startup-fallback rows.
- `factory/factory.yaml`: the edges out of `design`.


## Tickets
sk-xr6.56

## Skills
- Use `tdd` at the CLI seam (`test_launch.py` / `test_factory_step.py` with the suite's fakes).
- First test red: design round launched and retired, real build prepared, start not confirmed, `launch.py fallback` continues it: the log shows the build stage afterwards.
- Use the repo skill `verify-factory-stage-log` before committing.


## Decisions already made
- Fix the code, not the model: add the missing row(s) so a startup fallback from design logs the same stages a confirmed start from design would. Use only edges the factory already has.
- Remove finding D's lines from `known-findings.txt` and the skill's known-findings text once the check no longer reports them; add or adjust a mutant so losing the new row is caught.
- Leave finding E (sk-xr6.57) alone.


## Scope and boundaries
- **Allowed:** `launch.py` (`FACTORY_STEPS` and the fallback's step call), its tests, the stage-log skill's files.
- **Off limits:** `closeout.py`, `factory/factory.yaml` edges, docket.
- **Sibling builds:** sk-xr6.57 edits the same skill files and may edit `FACTORY_STEPS`; sk-xr6.52 edits `launch.py prepare`; sk-xr6.53 edits `check_approval`.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI test passes; `check.py` no longer lists the three `log says design` lines; all mutants caught.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.56 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.56-fallback-after-design. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
