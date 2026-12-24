# sk-xr6.19 build report

Commit: `fb10faa4ce831a5bfc1ed803846bbea97d814440` on `fix/sk-xr6.19-stage-retry`. The worktree is clean.

## Changes

- `skills/dispatch/scripts/loop_record.py` reads the docket stage after a nonzero exit. If docket already has the target, it appends the stage entry without another write. If the stage stayed unchanged, it waits two seconds and retries once. An unknown or different stage stops the retry.
- `skills/dispatch/scripts/launch.py` prints the docket diagnostics before the manual recovery commands. If both attempts fail, the report keeps both diagnostics.
- `skills/dispatch/scripts/test_launch.py` runs the real design-round start command against a fake docket. The tests cover a transient refusal, a permanent refusal, a nonzero exit after setting the stage on either attempt, and a read-back that finds a different stage.

## Evidence

- Red: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_design_stage_refused_once_is_logged_without_manual_recovery` failed before the fix. The launch succeeded, but the log ended at `select → prepare` and stderr printed a manual `--to design` command.
- Red: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_design_stage_persistent_refusal_reports_docket_errors_before_recovery` failed before the diagnostic fix. The exit report lost the first refusal and attached the recovery heading to the second refusal's `Try:` line.
- Green: the focused run passed all 24 tests, including the existing half-written recovery and same-process retry tests. Both full dispatch runs below also passed.
- `python3 .claude/skills/verify-factory-stage-log/check.py` found no rule breaks across 282 NoFaults states and 1,402 OneFault states. `nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py` caught all nine mutants. The model treats a stage-log write as one operation. The fake-docket CLI tests check the retry inside that operation.
- `docket check` in the main checkout returned `valid: true`. It printed existing ticket housekeeping warnings and no errors.

## Review notes

- **Standards:** Ready. The change stays at the docket subprocess boundary and keeps the existing append and factory flow. No open findings.
- **Spec:** Ready. The CLI tests cover all three specified outcomes. The change does not touch docket or change how an already half-written entry is recovered. No open findings.
- **Risk:** Ready. The retry and append run under the existing loop lock. Executable CLI tests show that an applied write is not repeated and an unexpected stage is not retried over. No open findings in scope. The tests do not simulate a separate writer changing docket between read-back and retry. The loop lock only serializes stage-log writers that use it.

I did not recreate the original refusal against the real docket repository. The original cause of the refusal remains unknown. The stage-log verification skill's documented sync SHA also predates changes already on the brief's base. A separate `/maintain-formal-verification-skill` pass can check that drift. No implementation work remains for this ticket.

## Final gates

`closeout.py gate sk-xr6.19` exited 0 and printed `check_gate sk-xr6.19: ok` and `gates fix/sk-xr6.19-stage-retry: ok`. `builds/sk-xr6.19/gates.json` records exit 0 for these commands, in order, on `fb10faa4ce831a5bfc1ed803846bbea97d814440`:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

Herdr gate terminal `t36s` exited normally. No interactive test sessions were started.
