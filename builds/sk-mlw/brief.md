# Brief: sk-mlw

## This build
- Ticket: sk-mlw
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-mlw-restart-resume-at on fix/sk-mlw-restart-resume-at
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-mlw-restart-resume-at
- Base: ec69d30c2e40926920922ff727273198b6932bbd
- Report: ~/dev/utils/skills/builds/sk-mlw/report.md
- Test-session model: google-ai-ultra/gemini-4-neon

## Goal
When `launch.py restart` restarts a build that's in a fix round (stage `correct`), its recovery event resumes at `correct`, not `build`, so Foreman reads the hold as cleared. On 2026-12-24, `builds/sk-xr6.91/loop.md` rows 47 and 56 were written with `resume_at: build` while the stage was `correct`. The runner kept the build held, and the next `correct → review` move disagreed (sk-mlw).


## Read first
- `docket show sk-mlw` in the main checkout, including the cause note.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/launch.py` around line 2256: `destination = {} if recovery_grant else {'resume_at': 'design' if design_round else 'build'}`.
- `factory/factory.yaml`: which `resume_at` values a recovery may target from each stage (recovery edges); `loop_record.py`'s check of `resume_at`.
- `builds/sk-xr6.91/loop.md` in the main checkout (read-only): rows 38–58.
- Other writers of `recovery` with `resume_at`: `launch.py resume`, `fallback` (`resume_session`), `closeout.py`. Check that each resumes at the build's current stage.


## Tickets
sk-mlw

## Skills
- Use `tdd` at the `launch.py` CLI seam (`test_launch.py`): first red test, restarting a parked build whose last stage is `correct` writes a recovery with `resume_at: correct`.
- Use `verify-factory-stage-log` before committing: this changes a `factory_event` call.


## Decisions already made
- Resume at the stage the build is in when it's restarted: `correct` for a fix round, `design` for a design round, `build` otherwise. Take it from the stage log, not from guesswork.
- If the factory table doesn't allow that `resume_at`, fix the call, not the table, unless the table is plainly missing the edge. In that case stop and say so in the report.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/launch.py` (recovery destinations only), `closeout.py` (same, if affected), their tests.
- **Off limits:** `factory/factory.yaml` without a report note; foreman; past `loop.md` records.
- **Sibling work:** sk-xr6.93 (Codex harness) and sk-xr6.95 (early regate) are building in `launch.py` and `closeout.py`. Keep the change to the recovery destination lines.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal with `TMPDIR=/var/tmp`, one full suite at a time, focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: restart from `correct` resumes at `correct`; from `build` at `build`; a design round at `design`; the same holds for `resume` and `fallback` if they write a destination.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mlw --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-mlw-restart-resume-at. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
