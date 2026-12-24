# Brief: sk-xr6.57

## This build
- Ticket: sk-xr6.57
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.57-unconfirmed-round-retire on fix/sk-xr6.57-unconfirmed-round-retire
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.57-unconfirmed-retire
- Base: b70f38a729e906137362430bcf57ffdf4a0b83b3
- Report: ~/dev/utils/skills/builds/sk-xr6.57/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When a design round is prepared, its start fails to confirm, and it is retired with `closeout.py retire --design-round --discard-design-branch`, the ticket's next `launch.py prepare` logs an allowed step. Today the retire logs nothing and the next prepare logs `prepare -> select`, which the factory has no edge for, so the build is counted off-graph in the tally.


## Read first
- `docket show sk-xr6.57` in the main checkout.
- `AGENTS.md` in the worktree.
- `.claude/skills/verify-factory-stage-log/SKILL.md`: "Known findings" (finding E), `known-findings.txt` and `replay.py`.
- `skills/dispatch/scripts/closeout.py`: `read_build` and the retire plan for a design round (what it logs and when); `launch.py` `prepare_build` and `FACTORY_STEPS`.
- `factory/factory.yaml`: the edges out of `prepare`.


## Tickets
sk-xr6.57

## Skills
- Use `tdd` at the CLI seam: a temp repo on the real `launch.py` and `closeout.py` with the suite's fakes.
- First test red: prepare a design round, fail its start (Terminal recorded, log at prepare), retire with the discard flag, prepare again: no off-graph row.
- Use the repo skill `verify-factory-stage-log` before committing.


## Decisions already made
- Fix the code: the retire of an unconfirmed design round logs the stage it should (the same end a retired unstarted build reaches), so the next prepare starts a new build's log. Use only edges the factory already has; if none fits, stop and report the edge needed.
- Remove finding E's line from `known-findings.txt` and the skill text once the check no longer reports it; a mutant catches losing the fix.
- Leave finding D (sk-xr6.56) alone.


## Scope and boundaries
- **Allowed:** `closeout.py` retire's stage logging for this case, `launch.py` only if `prepare` must change, their tests, the stage-log skill's files.
- **Off limits:** `check_retire`'s design proofs, `factory/factory.yaml` edges, docket.
- **Sibling builds:** sk-xr6.56 edits the same skill files and `FACTORY_STEPS`; sk-xr6.54 edits `closeout.py approved`; sk-zss.6 edits publish.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal. If it says the main checkout lock is busy, retry after a minute.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The CLI test passes; `check.py` no longer lists `build is prepared | logs prepare -> select`; all mutants caught.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.57 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.57-unconfirmed-round-retire. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
