# Brief: sk-xr6.73

## This build
- Ticket: sk-xr6.73
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.73-consumer-contract on chore/sk-xr6.73-consumer-contract
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.73-consumer-contract
- Base: 93499b8d1dd441b7418e9c75b37b964848dd0b43
- Report: ~/dev/utils/skills/builds/sk-xr6.73/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Dispatch declares that it understands docket's consumer contract v1, so docket installs stop naming the launcher as behind. docket-nwi.35 (docket PR 507, 3e2e00f5) publishes the contract with `docket contract --json`; its installer refuses while `~/.config/docket/consumer-contract/launcher.json` is missing or older than the contract. Dispatch must check the contract against what it actually handles, then write the declaration.


## Read first
- `docket show sk-xr6.73` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/docket/builds/docket-nwi.35/report-r2.md`: the v1 contract JSON (consumers, `pickup_values`, `launcher_fields`) and the declaration path. Read only; do not edit the docket checkout.
- `skills/dispatch/scripts/go-state.py`: `PICKUPS` (line ~55), `STOPPED`, and every place it reads fields from `docket ready --go --json` and `docket capacity --json`.
- `skills/dispatch/scripts/launch.py`: where it reads capacity, grants and slot asks.
- `scripts/link.py`: its dry-run default and `--apply`.


## Tickets
sk-xr6.73

## Skills
- Use `tdd` at the CLI seam with a fake `docket` on `PATH` (as other dispatch tests do).
- First test red: a fake `docket contract --json` printing v1 as in the docket report makes the check pass and write `{"version":1}` to the declaration path under a temporary `HOME`; today nothing writes it.
- Then: an extra pickup value dispatch does not handle fails, names the value and writes nothing; a `launcher_fields` list missing a field dispatch reads fails, names the field and writes nothing; a docket without `contract` (unknown command, as the installed docket is today) fails with a message saying docket is too old and writes nothing.


## Decisions already made
- The known pickups come from `go-state.py`'s `PICKUPS` (one source, not a second copy). The fields dispatch reads are one declared table in the new check, keyed as `launcher_fields` keys them (`ready --go`, `capacity`, `capacity.granted[]`, `slot ask`), with a test that it matches what the scripts read.
- If dispatch today reads a field that v1 does not list (for example a `capacity` key outside the six listed), do not drop the read or pass the check anyway: stop and report the field and where it is read. That is docket's gap to fill (docket-nwi.41).
- `scripts/link.py --apply` runs the check and writes the declaration only when it passes; a dry run prints what it would write. A failed check prints the reason and leaves the skill links' result unchanged (exit nonzero after linking).
- Write the declaration atomically (temporary file and rename), creating the directory if needed. Never write a version the check did not pass.
- Out of scope: `docket slot redeem` (docket-nwi.33) and new `launcher_fields` (docket-nwi.41).


## Scope and boundaries
- **Allowed:** a new check module under `skills/dispatch/scripts/` (or `scripts/`), its tests, `scripts/link.py` and its tests, a line in `README.md` or `skills/dispatch/launch.md` saying link.py writes the declaration.
- **Off limits:** the docket checkout, docket's installer, `closeout.py`'s gate supervisor, the behaviour of `go-state.py` and `launch.py`.
- **Sibling work:** sk-xr6.72 may run beside you in `closeout.py`'s gate supervisor; open PRs 319, 320, 323 touch `closeout.py` retire and publish. Stay out of those.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.
- The installed docket has no `contract` command yet, so the on-machine check in the ticket's How to check is for after docket's install; say so in the report and show the "too old" message instead.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The four tests above pass, plus one that `link.py` without `--apply` writes nothing.
- `python3 scripts/link.py` (dry run) on this machine prints the docket-too-old reason and changes nothing.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.73 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.73-consumer-contract. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
