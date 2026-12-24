# sk-xr6.16 — Factory runner workers

## What changed

- Registered reviewer, briefer, writer, answerer, recovery, follow-up and presenter in `factory/factory.yaml` under `x-house.runnerWorkers`. Each `worker.md` pins its harness, model, effort and timeout and describes its packet and result. The house checker requires those launch fields for runner workers; builder, coordinator, stages, edges and loop records are unchanged.
- `launch.py worker NAME TICKET [--round N] [--packet FILE]` starts a Herdr child of the caller (no own space, no outlive flag) with the ticket, worker and round labels. It applies the usual model fallback rules and prints `address`, `worker`, `harness`, `model`, `round` and `timeout_seconds` as JSON. The initial message is the fixed worker prompt followed by a reference to the absolute packet path. Neither `hc run` nor `hc send` has to carry the packet contents in argv; the caller keeps the file until the agent ends. The runner owns waiting and enforcing the agent timeout.
- `validate_result.py verdict FILE [--head SHA]` reads block-style YAML front matter in the review document. `validate_result.py recovery FILE` reads JSON. Each writes the validated record as JSON on success. The verdict validator rejects malformed or stale heads, empty sent-back reasons, unknown axes and findings verdicts without a critical or important finding. The recovery validator checks outcome-specific fields; it does not authorize a transition or verify owner assent.

## Evidence

- Test-first failures: the factory checker initially accepted workers missing required launch fields; `launch.py` rejected the new subcommand as unknown; the validator initially missed malformed/stale verdicts and accepted malformed recovery records. Focused suites passed after implementation. Fake-Herdr tests exercise all seven launches, Pi and guarded agy argv, fallback, parent/labels, a large packet kept off argv, and the model-only argv change.
- OFS gate: `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py` validated nine workers with zero errors. `git diff --check 178f10dbea0a016088b58b4fd1da929d0f98ab14...HEAD` produced no output. Offline `docket check` reported valid with no errors (unrelated repo warnings).
- The first recorded gate run at `dd82310` caught an old negative fixture that treated `reviewer` as nonexistent. Changed the fixture to `missing-worker`; the focused module then passed all 15 tests. All five ordered gates were rerun at the new HEAD.

## Review notes

- **Standards — Ready.** Reviewed the committed diff against `178f10dbea0a016088b58b4fd1da929d0f98ab14`. Validation stays on the stdlib Python 3.9 path. The new launch effect does not add a lifecycle or change the builder/coordinator paths. Fixed the launch check to validate the same worker snapshot used to construct argv, rather than checking one read and trusting a second.
- **Spec — Ready.** Checked decisions 10, 17, 18, 21, 22 and 37 and acceptance 16. No open Critical or Important findings. The foreman wiring, builder rounds and loop record are outside this slice.
- **Risk — Ready.** Fake processes verify the exact launch and validator wire contracts (proof level 4). Fixed an agy launch path that would have replaced a differing local hooks file; the refusal test verifies the file survives and no terminal starts. The OFS schema and full suites confirm the worker registry extension does not change the stage graph or existing dispatch paths. Live Herdr agent startup and actual provider turns were not exercised; the brief specifies fake-Herdr checks. No child test terminals were started.

## Commits and final gates

- `dd82310ca67a15848febf300acf177d20a3178ae` — Add factory runner worker launch and result contracts.
- `0844df2f002a424bf31bc47a23e797b90ed35ec3` — Keep missing-worker fixture distinct from reviewer. Passing HEAD; worktree clean.

Recorded with `closeout.py gate sk-xr6.16` from the main checkout, in this exact order:

1. `python3 scripts/check.py`
2. `python3 -m unittest discover -s scripts`
3. `python3 .claude/skills/verify-factory-stage-log/check.py`
4. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output: `check_gate sk-xr6.16: ok` and `gates feat/sk-xr6.16-workers: ok`. `builds/sk-xr6.16/gates.json` records exit 0 for all five at the passing HEAD. No remaining work in this slice; coordinator owns publication.
