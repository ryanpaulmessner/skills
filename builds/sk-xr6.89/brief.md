# Brief: sk-xr6.89

## This build
- Ticket: sk-xr6.89
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.89-watch-skipped on feat/sk-xr6.89-watch-skipped
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.89-watch-skipped
- Base: 6bf2d4296d6d7597ceab3854a832d8de1e998051
- Report: ~/dev/utils/skills/builds/sk-xr6.89/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Foreman's watcher can record a comparison it skipped because its pinned factory table is behind the live `factory/factory.yaml`, and `loop_record.py tally` counts those separately. Today `loop_record.py runner <ticket> watch …` accepts only a boolean `agree`. The refusals are `watch runner field agree must be bool`, `watch runner record requires agree` and `unknown runner kind watch_skipped`. So the skipped comparisons vanish.


## Read first
- `docket show sk-xr6.89` in the main checkout.
- `AGENTS.md` in the worktree.
- `~/dev/utils/foreman/builds/fm-0v5.25/report.md` (read-only): the probe commands and refusals.
- `skills/dispatch/scripts/loop_record.py`: `RUNNER_FIELDS`, `RUNNER_OPTIONAL_FIELDS`, `_check_runner_fields`, the `watch` kind, and `tally`.
- `skills/dispatch/scripts/test_loop_record.py`: the watch and tally tests.
- `docs/specs/factory-runner.md`: where watch records are documented.


## Tickets
sk-xr6.89

## Skills
- Use `tdd` at the `loop_record.py` CLI seam.
- First test red: a not-comparable watch record carrying both digests is refused today.


## Decisions already made
- Add one new runner record kind. Name it `watch_skipped`: Foreman already tried that name. It carries:
  - the stage-log index it skipped;
  - `table_digest`, the watcher's pinned factory digest;
  - `live_digest`, the live `factory.yaml` digest;
  - a short `reason`.
- Both digests are 64 lowercase hex characters and must differ, otherwise refuse. Invalid records append nothing.
- `watch` records with boolean `agree` are unchanged.
- `tally` reports not-comparable counts separately, and they never count toward the agreement streak.
- Document the record in `factory-runner.md` and tell Foreman's side in the report what fields to send.


## Scope and boundaries
- **Allowed:**
  - `loop_record.py`
  - `test_loop_record.py`
  - `docs/specs/factory-runner.md`
- **Off limits:** everything else, including the foreman repo.
- **Sibling work:** sk-xr6.90 is building in `launch.py` and `model_fallback.py`.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal with `TMPDIR=/var/tmp`, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests:
  - A `watch_skipped` record round-trips.
  - A missing or equal digest, or a malformed record, is refused and appends nothing.
  - Old `watch` records are unchanged.
  - `tally` counts skips separately.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.89 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.89-watch-skipped. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
