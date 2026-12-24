# Brief: sk-xr6.46

## This build
- Ticket: sk-xr6.46
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.46-abandon-retire on fix/sk-xr6.46-abandon-retire
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.46-abandon-retire
- Base: 350008900524e0ac9defdf083e8e1f14ac1a08a9
- Report: ~/dev/utils/skills/builds/sk-xr6.46/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When the factory runner abandons a build at the owner's word, its retire step works as the runner table says, and a hold can name the recovery agent working on it. Today runner row 34's `retire --keep` is refused, because `closeout.py retire --keep` needs exactly one of `--step`, `--question` or `--waits-on` and the row supplies none; and `loop_record.py` hold events are append-only with no way to attach the recovery agent's address after it is launched.


## Read first
- `docket show sk-xr6.46` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.9/report.md` (read-only): "Script and Docket contracts" and, under "Unavailable effects, guards and remaining work", the items "row 34 retire_keep" and "owner facts and attachment". Foreman's request, quoted: "an explicit no-ask abandon form of `--keep` that accepts an already recorded end, skips owner-ask creation and a second end write, and retains existing safety checks for retiring artifacts"; and "a linked address/receipt operation" to attach the recovery address after launch.
- `skills/dispatch/scripts/closeout.py`: `check_retire`, `ticket`, `remove_branch` and the `retire` argument parser.
- `skills/dispatch/scripts/loop_record.py`: the `event` command (`hold`, `recovery`) and its tests.
- `docs/specs/factory-runner.md` row 34 and `factory/factory.yaml` x-runner's abandon row.


## Tickets
sk-xr6.46

## Skills
- Use `tdd` at the CLI seam: `closeout.py retire` with real git and fake docket, hc and gh; and `loop_record.py event`.
- First test red: the abandon row's retire call, exactly as the table will give it, succeeds on a build whose stage log already ends, creates no owner ask and writes no second end row.
- Second test: after a hold event, a later appended line records the recovery agent's address against that hold, and reading the loop returns it with the hold. The hold line itself is never edited.
- Use the repo skill `verify-factory-stage-log` before committing: the stage log's writers change.


## Decisions already made
- Add a no-ask abandon form to `retire`; name the flag and say why in the report. It keeps every existing safety check on the worktree, branch and terminal, and it leaves the ticket open with no hold and no ask.
- A coordinator's `--keep` with `--step`, `--question` or `--waits-on` is unchanged.
- The recovery address is a new appended event linked to the hold, not an edit of it.
- The typed owner facts in the same report item (resume, abandonment) are sk-xr6.48 and wait on the owner's answer; leave them out.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/closeout.py` (`retire` only), `loop_record.py` (`event` only), their tests, row 34 in `factory/factory.yaml` and `docs/specs/factory-runner.md`, and the matching lines of `skills/dispatch/closeout.md` step 8 and `recovery.md` "Stage log".
- **Off limits:** `launch.py`, docket, the foreman checkout (read only).
- **Sibling builds:** sk-xr6.35 (`retire --spec-epic`, waiting to publish) adds a member to the same mutually exclusive group in the retire parser; expect a small merge. sk-xr6.38 edits `loop_record.py` `record_stage`. sk-xr6.47 adds runner lines to `loop_record.py` and may be building beside you.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- CLI tests show the no-ask abandon retire succeeds after a recorded end with no ask and no second end row, and the recovery address is recorded against an existing hold.
- The report gives the exact command forms for foreman.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.46 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.46-abandon-retire. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
