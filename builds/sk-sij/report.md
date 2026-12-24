# sk-sij report: launch.py round, Previous terminal and refused starts

Branch `fix/sk-sij-round-previous-terminal`, worktree `~/dev/utils/sij-round-output`.
Commit: `3908608` (full `39086089e9aaff7b9a167bfda4d05c0519f12c36`, the gate HEAD). Not pushed; no PR.

## What changed

- `launch.py` `prepare_round()`: `Previous terminal` is now in the stripped-field list. Before, a round on a loop that already had one appended a second line.
- `launch.py` brief path printing: the path is printed only once the round is committed (the `round_guard` point in `start()`, or right after prepare for a round with no `--from`). A refused round prints nothing on stdout.
- `launch.py` `main()` round branch: a refusal before commit still restores `loop.md` byte-for-byte (sk-69t, kept) and now says `round rolled back, loop.md unchanged; when the cause clears, rerun: launch.py round <ticket> --from <FILE>` with the real path filled in. Non-ValueError failures re-raise unchanged.
- `test_launch.py`:
  - new `test_round_on_loop_with_previous_terminal_writes_one`
  - new `test_refused_round_at_start_rolls_back_with_rerun_hint` (limit reached; stderr reason, rollback and rerun; empty stdout; loop byte-identical; no brief-r2/report-r2; no `hc run`/`hc send`/`docket stage` calls)
  - `cli()` keeps `self.stdout`
  - One existing assertion changed in `test_resume_parked_build`: the third round expected `['t9', 't10']` for `Previous terminal`. That expectation encoded the bug. It is now `['t10']`.
- `loop_record.py`: not touched (not needed).

`loop_record.py` has no duplicate check in this repo. The "duplicate or empty Previous terminal" refusal the ticket cites is not in this repo, and grep of docket's source found no match (only build records). I could not locate the refusal, so I did not reproduce docket's usage text against a real duplicate. The fix removes the duplicate at its source and the new test asserts the single-line result.

## Evidence

- Before the fix, both new tests failed: loop had `['t8', 't9']`; the refused round printed `limit reached` with no rollback hint.
- After the fix: the focused tests pass (5 round tests), the full dispatch suite passes under system `python3` (679 tests, `OK`), and under `uv run --python 3.9` (679 tests, `OK`).
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `.claude/skills/verify-factory-stage-log/check.py` is not present in this worktree, so it was skipped (brief: "if present").

## Review notes

- Standards: fixed a too-long regex line in `prepare_round`. Open, minor: one test helper line (`previous_terminal_loop`'s `write_text`) is about 125 columns.
- Spec: all three required tests are present and pass. Deviation: the rerun command prints the real `--from` path, not the literal `FILE`, so it can be copied as is.
- Risk, persistence: existing loops that already have a duplicate `Previous terminal` heal on their next round (the strip regex removes every such line). No loop is rewritten outside a round.
- Risk, wire format: on refusal, `round` stdout is now empty (it previously printed the brief path). On success the brief path still prints before the terminal address.
- Risk, concurrency: unchanged. The brief path prints under the same git lock as before.
- Risk, public API: none changed.
- Unverified: the real docket `doc show loop` usage error (not reproduced; see above). The real case `docket-sh3.7` was read-only and was not run.

## Gate runs

First run: `python3 scripts/check.py` ok; the unittest gate failed once with `test_closeout.FactoryStageTest.test_retiring_an_unchanged_build_logs_abandon_to_end`, a 10-second `launch.py prepare` subprocess timeout while the machine load average was 16–24 on 16 cores. That test passes alone (run twice). Re-run at the same HEAD passed:

```
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-sij \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Result: `check_gate sk-sij: ok`, `gates fix/sk-sij-round-previous-terminal: ok`, HEAD `39086089e9aaff7b9a167bfda4d05c0519f12c36`.

## Try it

No user-facing surface, no browser, no preview. Design: none. Reproduce with the tests:

```
cd ~/dev/utils/sij-round-output/skills/dispatch/scripts
python3 -m unittest test_launch.LaunchTest.test_round_on_loop_with_previous_terminal_writes_one \
  test_launch.LaunchTest.test_refused_round_at_start_rolls_back_with_rerun_hint
```

## Remaining work

None in scope. Discovered, not done (report only, no ticket filed here):
- Find the real docket refusal for a duplicate `Previous terminal` (docket repo, read-only from this build).
- Existing `docket-sh3.7` record: `Previous terminal: t2vv` and `Terminal: t2w5` are already single-line; the next round should not duplicate it.

## Terminals

None started. No `hc kill` needed.
