# Brief: sk-xr6.65

## This build
- Ticket: sk-xr6.65
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.65-typed-abandon on feat/sk-xr6.65-typed-abandon
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.65-typed-abandon
- Base: e42337c66f632a4dec4662e065c60e4c79591c57
- Report: ~/dev/utils/skills/builds/sk-xr6.65/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the owner abandons a build through docket's typed abandonment (docket-nwi.40, merged 2026-12-22 as docket PR 527, ee315abd), the factory runner reads it as its own instruction kind and row 34 (`from: "*"`, `event: abandoned`, `source: owner`, effects `log_end`, `retire_keep`) has a trusted fact to fire on. Nothing is inferred from free text or an ordinary confirmation.


## Read first
- `docket show sk-xr6.65` in the main checkout.
- `~/dev/utils/docket/builds/docket-nwi.40/report.md` (read-only): "CLI and runner contract" and the `instruct.py`/`go-state.py` bullets are the spec for the docket side. Commands: `docket instruction abandon <ticket> --reason … --json`, `docket instruction list [<ticket>] --json`, `docket instruction outcome <question-id> --acceptance <acceptance> --detail … --json`; row shape `{id, kind, ticket, build: {brief, terminal}, reason, acceptance, state}` with `state` in `pending|stale|handled`.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/go-state.py` (`pending_instructions`), `skills/dispatch/scripts/instruct.py`, `factory/factory.yaml` row 34 (~486), `docs/specs/factory-runner.md`, `skills/dispatch/go-queue.md` (pending instructions), `skills/dispatch/closeout.md` (`retire --keep … --abandon`).


## Tickets
sk-xr6.65

## Skills
- Use `tdd` at the CLI seam with a fake docket that answers `docket instruction list --json`. Use the `verify-factory-stage-log` skill before committing changes to factory.yaml.
- First test red: a `pending` abandon row for the current build (its `build.brief` and `build.terminal` match the ticket's `loop.md`) is not listed by `go-state.py --grants`; wanted: listed with kind `abandon`.


## Decisions already made
- `go-state.py` reads `docket instruction list --json` separately from note-based `pending_instructions` and lists only `kind == "abandon"`, `state == "pending"` rows whose `build.brief` and `build.terminal` match the ticket's current `loop.md` Brief and Terminal, carrying `id`, `kind`, `ticket`, `build`, `reason`, `acceptance`, `state` (for example as `pending_abandons`, and the board is `work`). A row for an earlier build, a `stale` or `handled` row, or free text never lists. A failed or unreadable list exits 1 (unknown), as other reads do. An older docket without `docket instruction` (unknown command) is treated as no rows, not a failure, until docket-nwi.40 is installed here.
- `instruct.py` gains `abandon-outcome <ticket> <question-id> --acceptance … --detail …`, which re-reads `docket instruction list <ticket> --json`, requires the same id, build and acceptance still `pending`, and then calls `docket instruction outcome`. It does not file abandonments (owner chat files them through docket) and adds no legacy note. Stop, resume and ordinary instructions stay on their paths.
- Row 34: its source is this typed record; its guard is "matching ticket and current build, not already handled". Say so in `factory.yaml` and `docs/specs/factory-runner.md`.
- `go-queue.md`: the coordinator's steps for a listed abandon: re-read, `closeout.py retire <ticket> --keep '<reason>' --abandon` (unchanged), verify retirement, then `instruct.py abandon-outcome`.


## Scope and boundaries
- **Allowed:** `go-state.py`, `instruct.py`, their tests, `factory/factory.yaml` row 34 and its model/mutants if the row's shape changes, `docs/specs/factory-runner.md`, `go-queue.md`.
- **Off limits:** `closeout.py retire --keep … --abandon` (sk-xr6.46), docket, owner chat's filing step.
- **Sibling work:** queued publishes (sk-xr6.81, .78, .26, .82, .74, .83, .84) land on main while you work; sk-xr6.78 changes `go-state.py` hold handling and sk-xr6.26 changes `factory.yaml` research edges. Keep your diff to abandonment.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.
- docket-nwi.40 is not installed on this machine yet; test against the fake docket. The docket coordinator will tell me when it is.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests: a pending abandon for the current build is listed with kind `abandon`; one for an earlier build, a stale or handled row, an ordinary confirmation or free text saying abandon is not; an unreadable list exits 1; an older docket without the command lists nothing; `abandon-outcome` refuses when the row is no longer the same pending record and records the outcome when it is.
- `check_factory`, the stage-log check and mutants pass.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.65 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.65-typed-abandon. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
