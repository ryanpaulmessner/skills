# sk-xr6.10 report: one failed stage-log write loses only that entry

Branch `fix/sk-xr6.10-log-failure`, worktree `~/dev/utils/xr610-log-failure`. Gate HEAD `09c4a63`.
Nothing pushed, no PR, no merge. No child sessions or terminals started.

## What changed

Coordinator's answer to my question: option A.

- **Printed recovery covers every skipped stage.** `factory_step` no longer stops at a failed write and names only that stage. The failed stage and every later stage of the procedure go in the recovery, in order.
- **Same-process retry (`go --self`).** `prepare` and `launch` run in one process, so the coordinator never gets to run a printed command in between. A stage this process could not log is kept in `_UNLOGGED`. The next `factory_step` in that process retries each pending stage once, in order, and only then plans its own steps. A retry that fails again does not block the launch: the own steps are planned behind the pending stages and added to the recovery.
- **Printing moved to process exit.** `report_unlogged` (registered with `atexit`) prints what is still unlogged when the process ends. A stage that was retried successfully is never printed, so a stale command cannot re-log it.
- **Model.** `FactoryStageLog.tla` gains `unlogged` (in-process) and `Exit` (process end moves it to the printed `repair`). `RetryLog` implements the retry. `RetryUnlogged` is generated from `launch.RETRY_UNLOGGED` by `tables.py`.
- **Known findings.** 29 OneFault lines were GONE after the first change and 9 more after the retry change. All 38 were removed. The 12 remaining lines are findings **A and B** (republish after `approved`, fix round during publish). Neither is in this ticket's scope.
- **mutants.py.** Added a OneFault mutant: `RETRY_UNLOGGED = False`. It is caught on `OneFault | StartTracked | build is building | log says prepare`. All 9 mutants are caught.
- **replay.py.** One added line: `report_unlogged()` after each procedure, so every procedure is its own process. Without it, pending stages leak across replay words.

Why option A and not B: B alone leaves `--self` with a printed recovery that misses `build`, because `launch` logs nothing when its row's stage is missing. The retry is the only way to log that step on-graph without new FACTORY_STEPS rows.

## Evidence

- **Tests, red then green.** `skills/dispatch/scripts/test_factory_step.py`, 5 tests, fake docket and a `record_stage` that fails on chosen calls:
  - second write of `publish visible` fails: recovery prints `try-it`, `publish` in order;
  - printed recovery run in order, then a later procedure, is on-graph;
  - later procedures after a failed write, including a later `prepare`, are on-graph;
  - failed `prepare` write under `--self`: launch's retry logs `prepare`, then `build`; no exit report;
  - double failure (prepare write and its retry): exit report prints `prepare` and `build`.
- **Dispatch suite**: `python3 -m unittest discover -s skills/dispatch/scripts`: 682 tests OK (677 before, +5).
- **Verify skill**: `check.py` last line `check: only the known findings` (exit 1, expected while A and B are known). No NEW lines. `mutants.py` exit 0. Replay of Finding C now reads `FAIL prepare hand:select hand:prepare launch publish published approved merged retired prepare` and every step is `allowed`.

## Gates

`closeout.py gate sk-xr6.10`, run from `~/dev/utils/skills` against `09c4a63`, all exit 0 (receipt `builds/sk-xr6.10/gates.json`):

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Verify skill (not a gate): `python3 .claude/skills/verify-factory-stage-log/check.py` last line `check: only the known findings`.

Commits (on the branch, oldest first): `1c1702a`, `8c9648e` (first version, superseded), `1f28b70`, `09c4a63`.

## Review notes

**Standards.** Pass, with one note: `RETRY_UNLOGGED` is a production-module constant that exists so the verify model and mutant can switch the retry off. It is documented in place. Adding a second such flag would be a sign the pattern is wrong.

**Spec (tickets).** Met. The OneFault findings from C are GONE. The retry and printed-recovery behavior is covered by tests. Phase 1 still refuses nothing.

**Risk.**
- *Open, persistence:* the recovery prints at process exit. If the process is killed (SIGKILL, a tool timeout) before `atexit` runs, the recovery is lost and the log stays behind. Before this change, the warning printed at the moment of failure. Mitigation options: print immediately as well as at exit, or accept the loss. I did not change this, because the coordinator asked for exit-time printing. Needs a decision.
- *Open, model:* `Exit` assumes every process ends normally. The model does not cover a kill.
- *Wire formats, public APIs, shared config:* none changed. Printed text changed: the warning says "log these by hand, in order", and multiple lines follow. `test_launch`'s check on `loop_record.py" stage demo-1 --to select` still passes.
- *Concurrency:* no new locking. `_UNLOGGED` is process-local. Two procedures on one ticket in two processes are out of scope, as before.

**Open findings (not fixed here, out of scope):** A (republish after `approved` logs nothing) and B (fix round during publish logs `publish`). Both are factory decisions, and the brief scopes them out.

## Follow-ups for the coordinator (not edited: outside the allowed files)

- `skills/dispatch/SKILL.md` line 32 says "run the command it prints". It should say "run the commands it prints, in order, before the next procedure".
- `.claude/skills/verify-factory-stage-log/SKILL.md`: "Known findings" C still says the coordinator runs one printed command and that later procedures log nothing. Mark C fixed and describe the retry. The Scope "Assumed" line about printed commands also needs updating. Replay usage (`hand:<stage>`) still works.
- Untracked `.pi/` in the worktree predates this build. Not committed.

## Remaining work

None for sk-xr6.10's three scoped items. A and B remain in `known-findings.txt`. The exit-time-print risk above needs your decision.

## Try it

Not user-facing; no preview, walkthrough or recording.
