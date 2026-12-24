# sk-xr6.85 — Typed answer relay metadata

Commit and passing HEAD: `435fd9c3510cb6e16cd2b363d2c7bedce32a8520` (`feat/sk-xr6.85-answerer-fields`). Clean worktree. Reviewed against `9f532f24e527a72b6d50d1e93d2c42bb62af9f98`.

## Changed

- `skills/dispatch/scripts/loop_record.py`: `runner <ticket> result <JSON>` now accepts two independently optional fields. `digest` is a string of exactly 64 lowercase hex digits: the SHA-256 of the result file bytes. `question_id` is a Docket question ID string (`<prefix>-q-<16 hex digits>`, same pattern as the answerer result). `worker`, `path`, and `outcome` remain required strings. Foreman should write a plain `outcome` such as `answered` or `owner`; the CLI still accepts old receipts, including legacy packed outcome strings, during rollout. It checks the digest's shape, not the file contents.
- `skills/dispatch/scripts/validate_result.py`: `answerer-packet <file>` validates a JSON object with a required `relay_target` object. Its exact fields are `address` (nonblank string), `cwd` (absolute path string), `pid` (positive JSON integer), and `created_ms` (positive JSON integer). The command checks the pin's shape, prints the whole packet as JSON on stdout, and does not alter the file. It leaves the other packet fields to the runner. It exits 1 on invalid input without printing a packet.
- `docs/specs/factory-runner.md`: documents the answerer packet and receipt fields. `launch.py worker --packet` only resolves the path and tells the worker to read it, so I added the standalone validator for Foreman to call after writing and on readback instead of changing the launcher. Neither the relay send nor `relay_attempt` / `relay_delivered` changed.

## Evidence

- Red: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_loop_record.LoopRecordCliTest.test_runner_result_round_trips_with_answerer_metadata` failed with `unexpected fields for result: digest, question_id`. With optional types added, `test_runner_result_refuses_malformed_answerer_metadata_without_appending` exposed the missing shape checks (`0 != 2` for malformed strings).
- Red: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_validate_result.ValidateResultTest.test_answerer_packet_round_trips_structured_relay_target` failed against the CLI stub (`{} != <packet>`). With parsing enabled but no shape check, both packet refusal tests failed (`0 != 1` for missing and malformed fields).
- Green: focused `unittest` run of five receipt tests (`test_runner_result_round_trips`, `test_runner_result_round_trips_with_answerer_metadata`, `test_runner_result_still_accepts_legacy_packed_outcome`, `test_runner_result_refuses_malformed_answerer_metadata_without_appending`, `test_runner_relay_receipts_accept_only_their_exact_fields`) and `test_validate_result`: 22 tests, `OK`. `docket check` in the main checkout returned `valid: true`, no errors, and existing ticket warnings.

## Review findings

- **Standards — Ready.** No findings. The two CLI seams use the existing fixture style and exact-type checks. No new state, transitions, or dependencies.
- **Spec — Ready.** No findings. Both fields round-trip together and alone; invalid metadata does not append. The packet test needs no `Relay target:` evidence line. Foreman's wiring and live relaying were out of scope.
- **Risk — Ready.** No findings in skills. The compatibility fact is that adding optional metadata does not change what the CLI accepts from old callers. Proof level 4: old plain and packed receipts round-trip at the CLI, malformed new receipts leave the log untouched, and relay receipts still enforce their exact fields. For Foreman's cutover, verify that it still compares the stored target with the live terminal and compares the stored digest with the current result bytes; the validators do not make either comparison. The change was not exercised in a live Foreman relay because Foreman was off limits.

## Final gates

`closeout.py gate sk-xr6.85` ran from the main checkout in Herdr terminal `t76f`. It exited 0 and printed `check_gate sk-xr6.85: ok` and `gates feat/sk-xr6.85-answerer-fields: ok`. `builds/sk-xr6.85/gates.json` pins the passing HEAD above and records exit 0 for each command in this order:

1. `python3 scripts/check.py` (includes `check_factory`)
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

No test sessions started. No remaining work in this build. Foreman's adoption of the fields is a separate change.
