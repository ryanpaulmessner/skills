# sk-xr6.10 round 2 report

Branch `fix/sk-xr6.10-log-failure`, worktree `~/dev/utils/xr610-log-failure`. Gate HEAD `34bc9f5`. Nothing pushed, no PR, no merge. No child sessions or terminals started; none to kill.

## What changed

1. **Merged `main`** (`2369424`, which contains PR 205 sk-xr6.8 and PR 207 sk-xr6.9). Merge commit `2d3bdda`.
   - Conflict only in `known-findings.txt`. I kept both sides, deduplicated them, then let `check.py` decide which lines are GONE.
   - `FactoryStageLog.tla` (the Round guard), `FACTORY_STEPS` and `mutants.py` auto-merged. I read the merged Round guard and the `('round', 'publish')` and `('round', 'integrate')` rows: they agree with each other and with the model.
   - Result: 51 known lines were all GONE. Findings A (sk-xr6.8), B (sk-xr6.9) and C (this ticket) are all fixed. I removed all 51 lines and rewrote the file header, which had described open findings.
2. **Immediate warning on a failed write** (`9d60e7e`). New `_warn_unlogged` prints when a write fails, in both the procedure's own writes and the retry. It names the stage, says the process retries it at its next stage-log step, and prints no command. The exit report is unchanged: commands only for stages still unlogged. Test: `test_failed_write_warns_at_once_naming_the_stage_without_a_command`.
3. **Docs** (`34bc9f5`):
   - `skills/dispatch/SKILL.md`: "run the commands it prints, in order, before the next procedure", plus what the warning means.
   - `.claude/skills/verify-factory-stage-log/SKILL.md`: Finding C marked fixed with the retry and the exit report; A and B marked fixed; the Scope counts updated to 302 and 1,530 states; the "Assumed" line updated; a note on the killed-process case; the ownership table rows updated to `RetryLog`, `Exit`, `_warn_unlogged` and `report_unlogged`.

Commits on the branch in order: `1c1702a`, `8c9648e`, `1f28b70`, `09c4a63` (round 1), `2d3bdda` (merge), `9d60e7e`, `34bc9f5`.

## Evidence

- `check.py`: exit 0, `check: no rule breaks`. Note: the brief expected the line "only the known findings". That line only prints while known findings remain, and none remain, so the wording differs and the exit code is what matters.
- `mutants.py`: exit 0. 9 of 9 caught, 0 MISSED.
- `test_factory_step.py`: 6 tests OK (including the new warning test).
- Replay of Finding C on merged code: `FAIL prepare hand:select hand:prepare launch publish published approved merged retired prepare`. Every step is on-graph, and the first warning names `select`, then the exit report lists `select` and `prepare`.

## Gates

`closeout.py gate sk-xr6.10`, run from `~/dev/utils/skills`, against `34bc9f5`. All exit 0. Receipt: `builds/sk-xr6.10/gates.json`.

1. `python3 .claude/skills/verify-factory-stage-log/check.py`: exit 0
2. `python3 .claude/skills/verify-factory-stage-log/mutants.py`: exit 0
3. `python3 scripts/check.py`: exit 0
4. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: exit 0
5. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: exit 0

## Review notes

Code review on the diff against `6ca64ed`, run in this session, no subagents.

**Standards.** Pass. `RETRY_UNLOGGED` is still a production constant that exists for the model and the mutant. It is documented where it is defined. No other findings.

**Spec.** Met. The OneFault findings from C are GONE; A and B are GONE from the merge. The warning and the exit report both behave as the brief asks, and a test covers the warning. Phase 1 still refuses nothing.

**Risk.**
- *Persistence and killed processes.* A killed process loses the exit report. The warning printed at the moment of failure names the stage the coordinator must check. Verified by test; the model does not cover a kill (stated in the verify SKILL).
- *Duplicate commands.* The warning prints no command, so the retry cannot be followed by a stale command for the same stage. The exit report lists only stages still unlogged at exit.
- *Wire formats, public APIs, shared config.* No change beyond the printed text. `test_launch`'s check on `loop_record.py" stage ... --to select` still passes.
- *Concurrency.* No new locking. `_UNLOGGED` is process-local, as before.

**Open (not fixed, out of scope):** a later process does not retry what an earlier process left unlogged. That is the existing contract: the coordinator runs the exit report's commands before the next procedure.

## Remaining work

None for sk-xr6.10. No open findings in `known-findings.txt`.

## Try it

Not user-facing. No preview, walkthrough or recording.
