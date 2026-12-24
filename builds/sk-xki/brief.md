# Brief: sk-xki

## This build
- Ticket: sk-xki
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xki-typed-events on fix/sk-xki-typed-events
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xki-typed-events
- Base: 6bf2d4296d6d7597ceab3854a832d8de1e998051
- Report: ~/dev/utils/skills/builds/sk-xki/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Coordinator holds and recoveries are logged with typed fields a runner can follow. Today `skills/dispatch/SKILL.md` → Factory tells the coordinator to run `loop_record.py event <ticket> --event needs-coordinator|hold|recovery --reason … --evidence …`. That legacy path (`record_event`, legacy=True) writes untyped rows. On 2026-12-23 sk-xr6.88's hand-logged hold (16:55:34Z) and recovery (17:13:11Z) had no `outcome`/`resume_at`, so Foreman's watcher read the build as held forever.


## Read first
- `docket show sk-xki` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/loop_record.py`: the `event` subcommand, `record_event` (legacy branch), what the positional `hold`, `hold-recovery`, `recovery`, `fallback` and `needs-coordinator` forms require.
- `skills/dispatch/scripts/test_loop_record.py`: the event tests.
- `skills/dispatch/SKILL.md` → Factory; `skills/dispatch/recovery.md` → Stage log; `skills/dispatch/go-queue.md` → Hold; every other `.md` that shows `--event`.
- `builds/sk-xr6.88/loop.md` in the main checkout (read-only): the two rows as written.
- Foreman's reading rule, read-only: a hold counts as cleared only after a recovery row with `outcome resume` and a `resume_at` the factory table allows.


## Tickets
sk-xki

## Skills
- Use `tdd` at the `loop_record.py` CLI seam.
- First test red: `event <t> --event recovery …` appends a recovery row without outcome or resume_at.


## Decisions already made
- The docs give only the positional typed form, with the fields each event requires. Put the full forms in one place (SKILL.md → Factory) and have the others link to it.
- The legacy `--event` form is refused for `hold` and `recovery` with a message naming the positional command. Keep `--event needs-coordinator` only if the positional form records the same thing; otherwise refuse it too. Reading old logs that contain legacy rows keeps working.
- Check every caller in the scripts (`launch.py`, `closeout.py`, `go-state.py`, …) for `--event` use and move them to the positional form.


## Scope and boundaries
- **Allowed:**
  - `loop_record.py`, `test_loop_record.py`
  - any dispatch script or test that calls the legacy form
  - `skills/dispatch/*.md`
- **Off limits:** the foreman and docket repos; past `loop.md` records.
- **Sibling work:** sk-xr6.91 is building in `launch.py` and `closeout.py` (slot-ask drop). Keep any change there to the `event` calls. sk-xr6.89 (`loop_record.py` `watch_skipped`) is queued to publish, so stay out of its runner code.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal with `TMPDIR=/var/tmp`, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests:
  - A hold and recovery written as the docs now say carry cause, state, outcome and resume_at.
  - The legacy form is refused for hold and recovery, naming the positional command.
  - Old legacy rows still parse.
- `grep -rn -- '--event' skills/dispatch/*.md` finds no instruction to use it.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xki --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xki-typed-events. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
