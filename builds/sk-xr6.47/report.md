# sk-xr6.47: Durable answer relay receipts

## What changed

`skills/dispatch/scripts/loop_record.py runner` now records a relay attempt and confirmed delivery as separate append-only facts. It checks the relay transition under the loop lock and calls `fsync` before returning success. Replaying an attempt without delivery returns `ambiguous`; it does not return `unsent`. No change to `watch`, `agent`, `result`, the factory stages, or `hc send`.

`docs/specs/factory-runner.md` decision 23 defines the receipts and the restart rule for both relay rows (15 and 16). Two lines are necessary because an answerer result cannot tell whether `hc send` ran, and an attempt cannot tell whether its reply was lost.

## Wire format for Foreman

Run from the receiving ticket repo's main checkout. Both kinds take exactly `relay_id` and `terminal`, as nonblank, single-line strings with no surrounding whitespace. The CLI adds `at` (UTC, second precision) and `kind`.

```sh
python3 /path/to/loop_record.py runner demo-1 relay_attempt '{"relay_id":"answerer-7","terminal":"t2"}'
python3 /path/to/loop_record.py runner demo-1 relay_delivered '{"relay_id":"answerer-7","terminal":"t2"}'
```

Example `loop.md` lines:

```text
- Runner: {"at": "2026-12-21T10:00:00Z", "kind": "relay_attempt", "relay_id": "answerer-7", "terminal": "t2"}
- Runner: {"at": "2026-12-21T10:00:01Z", "kind": "relay_delivered", "relay_id": "answerer-7", "terminal": "t2"}
```

Use the same `relay_id` for the same logical question on restart, including if the answer source or target terminal changes. Derive it from the durable handoff; do not mint one on each attempt. Replay in file order for the active build. Only a successful new `relay_attempt` append allows the send. A positive `hc send` reply allows `relay_delivered` for the same ID and terminal. On restart, a matched delivery lets the build resume without sending; an unmatched attempt holds with `result-unknown`. Neither a lost reply nor a failed receipt write licenses another send. No answer text is stored.

## Evidence

Tests ran at the real CLI seam against a scratch loop. Red first: `test_runner_relay_receipts_accept_only_their_exact_fields` saw `unknown runner kind` for both new kinds; replay then failed with `'unsent' != 'ambiguous'` after persisting an attempt. The duplicate/ordering test saw exit 0 instead of 2 for an unpaired delivery before the append guard. The injected sync-error test failed with `OSError not raised` before the sync was wired in. These tests now pass. The old kinds still round-trip and reject extra fields.

```sh
nice -n 19 env PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_loop_record
```

The focused module ran 69 tests, all passing, before the main syncs. After resolving the CLI help merge conflict, the five focused relay tests passed again; the final suites below ran on that merged HEAD. `git diff --check b70f38a729e906137362430bcf57ffdf4a0b83b3...HEAD` was clean. `docket check` returned `valid: true` with no errors and unrelated existing ticket warnings.

## Review findings

- **Standards: Ready.** The transition table declares both valid transitions, and the same replay checks govern appends. The local main merge conflicted beside `runner` help; the resolution preserves main's event parser and the new runner help. Reviewed the build diff against the brief pin and confirmed that the final delta from `b70f38a` still contains only the three scoped files. No Critical or Important findings. Inherited main features were not reviewed.
- **Spec: Ready.** CLI validation, restart classification, the two relay rows, and decision 23 match the brief. A delivery for another ID cannot clear an ambiguous attempt, and a changed terminal cannot reopen it. No Critical or Important findings. The Foreman executor and Herdr transport are out of scope.
- **Risk: Ready for the writer contract.** Level 4 evidence: the real CLI rereads durable lines, refuses a second attempt for the same ID even after retargeting, and rejects a delivery without a matching attempt. The sync-error test confirms the intended file has received the complete line before the simulated failure and that no success is reported. Rollout requirement: `foreman/lib/foreman/runner/records.ex:111` currently accepts only `watch`, `agent`, and `result`; teach it both new kinds and the restart rule before enabling receipt emission in Foreman. No live send, full Foreman restart, or physical power-loss test was run.

## Final gate

Implementation commit: `ba9b945f7763c3085756920402a97ecff4a053a9`. Synced local main at `07ac1ce`, then at `b70f38a` as directed. Final passing HEAD: `7129dfadaf8e1e7dd2c13502df3ff243f9d560da`. The worktree is clean. No push or PR.

Ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.47` from the main checkout in `t5r2`, with one `--gate` per line below, in order:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

All seven exited 0 in `builds/sk-xr6.47/gates.json` on the passing HEAD.

```text
check_gate sk-xr6.47: ok
gates feat/sk-xr6.47-relay-record: ok
```

Herdr terminals for coordinator close-out: `t5nt` and `t5py` (superseded gate runs, exited 0), `t5r2` (final gate, exited 0). No agent test sessions were started.
