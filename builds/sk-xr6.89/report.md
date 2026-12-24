# sk-xr6.89: Record skipped factory watch comparisons

## What changed

`skills/dispatch/scripts/loop_record.py` appends `watch_skipped` through the existing runner log lock. It rejects invalid fields before opening the log for append. `watch` still requires boolean `agree` and keeps the same fields.

`tally` counts one not-comparable comparison per skip record. It prints `runner watch skipped: N not comparable` and adds `watch.not_comparable` to JSON when nonzero. Skips do not count as agreements, disagreements, or no-matching-row results. They do not cover moves for Phase W or extend or reset the agreement streak. Without comparable watches, `phase_w` remains absent. Output without skips is unchanged.

`docs/specs/factory-runner.md` documents the record and tally. The CLI regression tests are in `skills/dispatch/scripts/test_loop_record.py`.

## Foreman handoff

Call `loop_record.py runner <ticket> watch_skipped <JSON>` from the ticket repo's main checkout when a measured digest mismatch causes Foreman to skip a move. Send exactly these fields:

| Field | Value |
|---|---|
| `stage_index` | Zero-based index among stage moves in the ticket's stage log, the same convention as `stage log index N` in watch facts. Do not count events or checks. |
| `table_digest` | The watcher's pinned factory digest. |
| `live_digest` | The live `factory/factory.yaml` digest. |
| `reason` | A short, nonblank single line, for example `factory digest mismatch`. |

Both digests must be 64 lowercase hexadecimal characters and must differ. The recorder adds `at` and `kind`; do not send those or `agree`. The index identifies the move in the record; the recorder checks its type and range (nonnegative), not its existence in the stage log. JSON consumers can read absent `watch.not_comparable` as zero.

## Evidence

- First red: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_loop_record -k watch_skipped_round_trips` expected exit 0 and got exit 2, `unknown runner kind 'watch_skipped'`. The same test passed after the kind was registered and checked that the record round-tripped without moving the stage.
- Validation red: with schema only, equal or malformed digests, a negative index, and blank or multiline reasons returned 0 instead of 2. With validation, the CLI tests confirm both missing-digest cases and malformed input return 2 and leave the log byte-for-byte unchanged.
- Tally red: before counting, the mixed run omitted `not_comparable`, and a skip-only run omitted `watch`. The green mixed fixture reads 16 agreements, 0 disagreements, 2 not comparable, 1 followed build, and a streak of 1. The skip-only case reports 1 not comparable and no Phase W summary.
- `cd skills/dispatch/scripts && TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_loop_record -k watch`: 10 tests, OK. The complete `test_loop_record` module ran 80 tests, OK. `git diff --check` passed. Offline `docket check --json` in the main checkout returned `valid: true` and no errors, with unrelated ticket warnings.

## Review against `6bf2d4296d6d7597ceab3854a832d8de1e998051`

### Standards

Ready. Validation stays at the runner input boundary. The record uses the existing lock and append path, and aggregation only separates two record kinds. No workflow state changes. No Critical or Important findings.

### Spec

Ready. The CLI tests cover round-trip, refusal without append, compatibility with boolean `watch`, and separate counting in text and JSON. The diff touches only the three allowed files. No Critical or Important findings.

### Risk

Ready within scope. The safety fact is that only comparable `watch` rows reach the existing stage matcher. This is verified at level 4 by the real CLI in scratch fixtures: a recorded skip neither extends nor resets the streak, and existing comparisons still follow the old rules. Existing JSON and text are unchanged when there are no skip records. Foreman producer integration was out of scope and was not run. Counts are per recorded row, not deduplicated by stage index. No Critical or Important findings.

## Final gates

Passing HEAD and only commit: `759c6ece47c20aeac7fb95b1e9f4b3e02a6d8f70`. Worktree clean. Herdr terminal `t7n6` ran the following from `~/dev/utils/skills`, with the gates executing in the build worktree:

```sh
env TMPDIR=/var/tmp nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.89 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

```text
check_gate sk-xr6.89: ok
gates feat/sk-xr6.89-watch-skipped: ok
```

Exit 0; `builds/sk-xr6.89/gates.json` records exit 0 for all seven commands on that HEAD. No work remains on this slice; Foreman can now wire its producer to the documented contract. No push or ticket status change. `t7n6` is finished and left for coordinator removal. No test sessions or preview were started.
