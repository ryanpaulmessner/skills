# sk-xr6.48 — Resume an owner-stopped build

## Changed

`go-state.py --grants` still emits `{id, ticket, kind}` in note order, even on an empty board. Before, an address-bearing stop was `stop` and all other instructions were `ordinary`. Now a non-stop whose stored text exactly equals `resume <its own ticket ID>` is `resume`; the other classifications are unchanged. `instruct.py` uses the same spelling in the existing stop reason. The coordinator still uses the existing outcome path for all non-stops; the note format, interrupt, binding-stop logic, and release behavior did not change. No Docket changes were needed.

## Foreman handoff: exact table changes

| Row | Before (`from / event / source / guard / to / effects`) | After |
| --- | --- | --- |
| 36 | `* / owner_hold / owner / — / held / []` | `* / owner_hold / owner / — / held / [log_hold, instruct_stop]` (`instruct_stop` only for a stop instruction, via `instruct.py stop <ticket> <id>`; no recovery agent) |
| 40 | No row | `held / owner_resume / owner / matching_owner_stop / return_to / [instruct_resume, log_recovery]` |

Row 40 is separate because it **requests** the release; row 39 (`held / [owner_released, owner_answered] / owner / — / return_to / [log_recovery]`) still **observes** a release or linked answer. Row 40 uses a pending `kind: resume` recorded after this build's completed stop, with the current hold linked to `instruction:<stop-id>` and no newer binding stop. Recheck before acting. Use `instruct.py outcome` for the resume instruction: record the attempt and completion through that contract so it releases the linked hold; verify the hold is gone before logging recovery and returning to the interrupted state. Do not use an unscoped release or treat an outcome note by itself as proof of release. Other instructions while held, including another stop, stay pending without a new hold or recovery agent. Rows 34–35 and 37–39 did not change.

## Evidence

- CLI RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py -k pending_instruction_kinds_on_empty_board` showed the explicit resume as `ordinary` instead of `resume`. GREEN: the same test passed; module passed 60 tests. The case also covers stop precedence, ordinary text, wrong ticket, extra words, wrong case, and an extra internal space.
- Table RED: `python3 -m unittest discover -s scripts -p test_check_factory.py -k held_owner_stop` returned `[]` for the required guarded row. GREEN: that module passed 37 tests; `python3 scripts/check_factory.py` reported `11 stages, 9 workers, 0 errors`. The regression reads the shipped YAML and checks both changed rows' contract, not a live Foreman step.
- `python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py` passed 10 tests, including actual CLI outcome processing against an instruction-linked hold and leaving a replacement hold intact. `docket check` in the main checkout returned `valid: true`, with unrelated existing records warnings.

## Review

- **Standards — Ready:** `state-machine-skeleton` puts the transition, guard and effects in `x-runner`, with no new runtime branching in the instruction lifecycle. The stop reason and classification share one exact spelling. Diff checked clean against the launch base; current-main diff contains only the six slice files.
- **Spec — Ready for the Skills slice:** matches the owner's recorded choice and the existing row 36 effect contract. No Critical or Important findings within scope. Foreman's runtime, build questions, and Docket behavior beyond the existing CLI contract were not part of this slice.
- **Risk — Ready for the Skills slice:** the new enum value does not change stored notes or coordinator release semantics. Proof level 4: CLI tests exercise the new projection, the existing release, and the replacement-hold refusal. Foreman must adopt the new event, guard and effects; replay or a lost reply between recording `done` and clearing the hold needs reconciliation in that adapter. No live Foreman or browser run was made.

## Follow-up

- Foreman: wire `owner_resume`, `matching_owner_stop` and `instruct_resume`; exercise a real or scratch stopped-build resume and non-resume/duplicate-stop observations. This branch specifies the transition; it does not deploy the executor.
- Row 34: a trusted abandonment fact or a verified linked owner-abandon answer needs a producer and consumer contract; it cannot be inferred from free text. Left to follow-up (separate from sk-xr6.46's retirement work).
- Row 38 → 39: a recovery `owner` result needs a typed question/step reference written by the worker and checked by its validator and Foreman; the referenced ask must resolve and the hold must actually clear. Not a table-only change. Recovery-address attachment and instructions arriving in `waiting` were also left unchanged.
- The stage-log skill sync pin already predates covered-file changes on the launch base. Left untouched per coordinator; the wider resync is on sk-xr6.49. The model and its mutants passed here; they do not model the new runner event.

## Final gate

Implementation: `e555adbff8dd64c60143fd5a624150d233ca8272`. Merged local main `07ac1ce87acdef92ee3ef9590092029100a8d27b` as directed; passing HEAD: `73583e84abfd03ca18bdf13d24a56dcf4e85b1bb`. Clean worktree. Gate terminal `t5p0` exited 0; no scratch Pi test terminals started. `builds/sk-xr6.48/gates.json` in the main checkout records all seven commands with exit 0:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Ran under `nice -n 19` via `closeout.py gate sk-xr6.48` from the main checkout, with one `--gate` per line in that order. Final terminal output:

```text
check_gate sk-xr6.48: ok
gates feat/sk-xr6.48-resume-instruction: ok
```
