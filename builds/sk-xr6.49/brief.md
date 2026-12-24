# Brief: sk-xr6.49

## This build
- Ticket: sk-xr6.49
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.49-restart-model on fix/sk-xr6.49-restart-model
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.49-restart-model
- Base: 688856728f4619296871f8d74da8689bf3dfc8e1
- Report: ~/dev/utils/skills/builds/sk-xr6.49/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The stage-log model check tests the restart rule dispatch really uses. Today `FactoryStageLog.tla`'s Restart action requires that the build has no commits, but sk-xr6.31 (commit e98c6af, merged) lets `launch.py restart` continue a build whose HEAD has commits descending from the recorded base when no report exists. The model is green on a rule the code no longer has.


## Read first
- `docket show sk-xr6.49` in the main checkout.
- `AGENTS.md` in the worktree.
- `.claude/skills/verify-factory-stage-log/SKILL.md`: how the model, tables, mutants and sync marker fit together, and its maintenance procedure.
- `skills/dispatch/scripts/launch.py`: `restart` and its preconditions as merged by sk-xr6.31 (`git show e98c6af`).
- `skills/dispatch/recovery.md`: "Terminal gone, work in worktree, no report".


## Tickets
sk-xr6.49

## Skills
- The seam is the model checker: `python3 .claude/skills/verify-factory-stage-log/check.py` and `mutants.py`.
- First add a mutant that restores the old no-commits guard and show it is not caught today; then change the guard so it is.
- Follow the skill's own maintenance procedure for every dispatch commit since its sync marker, not only e98c6af.


## Decisions already made
- **Changed 2026-12-21:** the owner ran `/maintain-formal-verification-skill` (step sk-s-37a84d5fc8ff9836). The model update already exists, uncommitted in the main checkout, saved as `~/dev/utils/skills/builds/sk-xr6.49/model-update.patch` (five files under `.claude/skills/verify-factory-stage-log/`, made against main 07ac1ce). It already fixes the Restart rule. Your work is now: merge local main, `git apply` that patch, confirm `check.py` exits 0 with only the known findings and `mutants.py` catches all 16, commit it unchanged, gate and report. Do not redo the pass or rewrite the model.
- The pass found two code bugs, listed in `known-findings.txt` (a startup fallback after a design round logs nothing; retiring a design round whose startup never confirmed, then preparing again, logs off-graph). They are ticketed separately. Do not fix them here.
- If the patch does not apply or a check fails, stop and report; do not repair the model yourself.
- The code is right and the model is stale: change the model to match `launch.py restart`, never the reverse.
- If the pass finds drift that needs a code change, or drift in the verify-merge-approval model, report it and stop short of fixing it.
- sk-zss.4 is adding a skip-review edge to the same model. Leave that edge alone.


## Scope and boundaries
- **Allowed:** files under `.claude/skills/verify-factory-stage-log/` only.
- **Off limits:** `launch.py`, `closeout.py`, `factory/factory.yaml`, `.claude/skills/verify-merge-approval/`.
- **Sibling builds:** sk-zss.4 (building) and sk-xr6.21 (waiting to publish) both edit `FactoryStageLog.tla`, `FactoryTables.tla`, `tables.py` and `mutants.py`. Keep your diff to the Restart action, its mutant and the sync marker, and expect a merge round.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A mutant restoring the old no-commits guard is caught; `check.py` and `mutants.py` pass.
- The sync marker names the commit the model was checked against, and the report lists each commit reviewed since the old marker and what it needed.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.49 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.49-restart-model. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
