# Brief: sk-xr6.73

## This build
- Ticket: sk-xr6.73
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.73-contract-v1 on feat/sk-xr6.73-contract-v1
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.73-contract-v1
- Base: a9b49541994a7e335aed367797a8d0818e29dcbd
- Report: ~/dev/utils/skills/builds/sk-xr6.73/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
After dispatch checks docket's consumer contract v1 against what it actually uses, it declares the launcher up to date. Then a docket install no longer names the launcher as behind or needs `--accept-behind launcher`. The installed docket prints the contract today: `docket contract --json` reports version 1. `~/.config/docket/consumer-contract/` holds only `guard-hook.json`.


## Read first
- `docket show sk-xr6.73` in the main checkout.
- `AGENTS.md` in the worktree.
- `docket contract --json`, live output (read-only).
- `builds/docket-nwi.35/report.md` in `~/dev/utils/docket` (read-only).
- `skills/dispatch/scripts/go-state.py` and `launch.py`: every `pickup` value they branch on, and every field they read from `docket ready --go --json`, `docket capacity --json` (and its `granted[]`) and `docket slot ask`.
- `scripts/link.py` and its tests.


## Tickets
sk-xr6.73

## Skills
- Use `tdd` at the CLI seam with a fake `docket` on PATH, the way existing dispatch tests fake it.
- First test red: v1 as printed passes and writes `{"version":1}`; an extra pickup value, or a field dispatch reads that isn't listed, fails, names it and writes nothing.


## Decisions already made
- Keep one declared list in dispatch: the pickup values it handles and the `launcher_fields` it reads, per docket command. The check compares that list with the live contract.
  - Every contract `pickup_values` entry must be handled.
  - Every field dispatch reads must be listed.
  - Unknown `version` fails.
  - The error names what is missing.
- Write `~/.config/docket/consumer-contract/launcher.json` (`{"version":1}`, honouring `XDG_CONFIG_HOME` if docket does; check docket's source) only after the check passes. Write it atomically. Never touch `guard-hook.json`.
- Run it from `scripts/link.py --apply`, as a small step that link calls. Also make it runnable alone, for example `python3 skills/dispatch/scripts/docket_contract.py check|declare`. A dry run (`link.py` without `--apply`) only reports.
- A test keeps the declared list honest. It fails if `go-state.py` or `launch.py` gains a pickup value or field read that the list lacks, with a simple source scan or shared constants, whichever is smaller.
- Not in scope: `docket slot redeem` (sk-xr6.74, in review) and new `launcher_fields` (docket-nwi.41).


## Scope and boundaries
- **Allowed:**
  - a new `skills/dispatch/scripts/docket_contract.py` and its test
  - `scripts/link.py` and its test
  - small read-only references in `go-state.py` or `launch.py`, only if constants are shared
  - one line in `skills/dispatch/launch.md` or the repo README on what install now does
- **Off limits:** the docket repo, and any real write to `~/.config` during tests (use a temporary HOME / XDG dir).
- **Sibling work:** sk-q7r (docs, `skills/tickets`) is building. Nine skills PRs are merging one by one. PR 339 (sk-xr6.74) changes grant redemption in `launch.py`; don't edit that code.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`), one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: v1 passes and writes the declaration; an unknown pickup value, an unlisted field or an unknown version fails, names it and writes nothing; the dry run writes nothing.
- Live, from the worktree: the check passes against the installed docket. Report the command and output, and don't write the real declaration file from the build. The coordinator declares it from main after merge.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.73 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.73-contract-v1. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
