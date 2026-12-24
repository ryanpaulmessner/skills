# Brief: sk-xr6.60

## This build
- Ticket: sk-xr6.60
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.60-restart-guard-mutant on fix/sk-xr6.60-restart-guard-mutant
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.60-restart-guard-mutant
- Base: b70f38a729e906137362430bcf57ffdf4a0b83b3
- Report: ~/dev/utils/skills/builds/sk-xr6.60/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The stage-log model check fails if someone puts the old "restart only an untouched build" rule back into the model. Today the model allows a restart of a build that has commits, matching `launch.py restart`, but no mutant shows the old rule would be noticed: the safety rules do not require an action to stay reachable.


## Read first
- `docket show sk-xr6.60` in the main checkout.
- `AGENTS.md` in the worktree.
- `.claude/skills/verify-factory-stage-log/SKILL.md`, `FactoryStageLog.tla` (the `Restart` action), `mutants.py`, `check.py`.
- `builds/sk-xr6.49/report.md` in the main checkout: "Spec" under Review notes, which says what the witness needs.


## Tickets
sk-xr6.60

## Skills
- The seam is `mutants.py`: a new mutant that restores `~commits` on `Restart` must be reported as caught.
- First red: add the mutant; it is not caught.


## Decisions already made
- Add a checked witness or required transition: restart after `Work` has set commits, terminal gone, HEAD descending from the base, no report. It holds on the current model and fails with `~commits` restored.
- No rule is weakened, no bound reduced, no dispatch code changes. The sync commit moves only if you confirmed the covered files since it.


## Scope and boundaries
- **Allowed:** files under `.claude/skills/verify-factory-stage-log/`.
- **Off limits:** everything else.
- **Sibling builds:** sk-xr6.56 and sk-xr6.57 edit `known-findings.txt`, `mutants.py` and the skill text for findings D and E. Keep your diff to the Restart witness and its mutant.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- `check.py` exits 0 with only the known findings; the new mutant is caught along with all others.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.60 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.60-restart-guard-mutant. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
