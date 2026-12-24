# Brief: sk-xr6.39

## This build
- Ticket: sk-xr6.39
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/xr6-39-regate-fact on fix/sk-xr6.39-regate-fact
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-39-regate-fact
- Base: e74714941c9915f64af6933a58939f9c992dc14b
- Report: ~/dev/utils/skills/builds/sk-xr6.39/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
x-runner rows 29 and 30 (`merging`, `merge_failed`) name the result of `closeout.py regate` as the fact both guards read. Row 29 drops `regate` from its effects. A reader or a model of the table then runs regate once, as the fact, never again as an effect. Foreman already behaves this way.

The finding came from foreman's coordinator, in their fm-0v5.7 build. Today both guards need regate's result, but row 29 lists `regate` as an effect after its guard, and row 30 never runs it.


## Read first
- `docket show sk-xr6.39` in the main checkout.
- `factory/factory.yaml`: the x-runner rows for `merging` / `merge_failed`, and how the other rows name facts they gather before a guard. Follow that existing convention; don't invent a new one.
- `docs/specs/factory-runner.md`: rows 29 and 30, and any section on gathered facts or guards.
- `scripts/check_factory.py` and its test.
- The design pack that lists the regate result as a gathered fact: find it under `docs/` with `rg -n regate docs`.


## Tickets
sk-xr6.39

## Skills
- If `check_factory` checks effect or fact names, add a test that fails on the old rows first.
- Use the `verify-factory-stage-log` skill. The stage-log check and its mutants must pass.


## Decisions already made
- Regate runs once, as the gathered fact.
- Row 29 keeps `approved` as its effect.
- The other rows don't change, and neither does foreman.


## Scope and boundaries
- **Allowed:** `factory/factory.yaml`, the spec, `check_factory.py` and its test.
- In the report, give the exact before and after of both rows, so I can pass it to foreman.
- **Sibling work:** sk-xr6.34 and other publishes touch `launch.py` and `closeout.py`; stay out of those.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Rows 29 and 30 read the regate fact and run no regate effect.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.39 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-39-regate-fact. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
