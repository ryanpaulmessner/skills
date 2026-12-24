# Brief: sk-xr6.36

## This build
- Ticket: sk-xr6.36
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-36-row37-return-to on fix/sk-xr6.36-row37-return-to
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-36-row37-return-to
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-xr6.36/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
A held build that recovers resumes exactly where it stopped, so it never skips a guarded step such as the design pick. Narrow x-runner row 37 (`recovery_resume`) so its destination is only the interrupted state, `return_to`. From there, the normal rows move the build on from the records at the next read.

This is the owner's final rule, fm-q-b0f991ac71a0aa4f, which replaces fm-q-cc56e9defa91ec90. Foreman's model check found that row 37's "any state one blueprint edge away" lets a build held while designing resume at building, past the design-pick guard.


## Read first
- `docket show sk-xr6.36` in the main checkout.
- `docs/specs/factory-runner.md`: row 37 and its decision text.
- `factory/factory.yaml`: the x-runner rows, especially 37.
- `scripts/check_factory.py` and its test.
- Foreman's trace, read-only: `~/dev/utils/foreman/builds/fm-0v5.3/report.md`.


## Tickets
sk-xr6.36

## Skills
- Use `tdd`.
- `check_factory` refuses a row 37 destination other than `return_to`. Show that test failing on the old row first.
- Use the `verify-factory-stage-log` skill. The stage-log check and its mutants must still pass.


## Decisions already made
- The rule is the owner's, as quoted in Goal. Don't reword its meaning.
- The other runner rows don't change.
- Foreman's model stays as it is.


## Scope and boundaries
- **Allowed:** the spec, `factory/factory.yaml`, `scripts/check_factory.py` and its test.
- **Don't edit:** foreman. In the report, give the exact before and after of row 37 (destination, guard and comment), so the coordinator can pass it to foreman.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The spec, the decision text and row 37 state the owner's rule.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.36 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-36-row37-return-to. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
