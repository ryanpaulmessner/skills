# sk-xr6.2 report: stage log in the loop record

Status: complete. Commit `c076720` on `feat/sk-xr6.2-stage-log`. Not pushed.

## What changed

Only `skills/dispatch/scripts/loop_record.py` and `skills/dispatch/scripts/test_loop_record.py`.

- `loop_record.py stage TICKET --to STAGE --reason R --evidence E --foreman ADDR`
  - Appends one `- Stage log: {json}` line to the build's `loop.md`, under the same `flock` the existing `update` uses.
  - Entry fields: `at` (UTC), `from`, `to`, `graph` (`allowed` or `off-graph`), `reason`, `evidence`, `foreman`.
  - Sets the docket stage to `to` with `docket stage`. The docket call happens before the append, so a failed docket call writes nothing.
  - A step the factory doesn't allow is still written, marked `off-graph`.
- `loop_record.py event TICKET --event NAME --reason R --evidence E --foreman ADDR`
  - Names come from `x-house.stageEvents` (fallback, recovery, hold, needs-coordinator).
  - Appends a `kind: event` entry with the current stage. The stage and the docket stage don't change.
- `loop_record.py tally [loop.md ...]` (default `builds/*/loop.md`)
  - Prints builds with a stage log, whole-flow builds of 10 (spec decision 6), off-graph steps, and whether the last 5 builds are clean.
- Transitions come from `factory/factory.yaml`, read with `scripts/check_factory.py`'s `parse_yaml_mapping`. The factory is validated with `check_factory` first. Nothing is copied into code.
- `update`, `launch.py`, `closeout.py` and `factory/` are unchanged. Nothing calls the new log yet (sk-xr6.4).

Decisions I made that the brief left open:
- Abandon (`x-house.abandon`, from any stage to `end`) is `allowed`. Stage `end` writes docket stage `end`.
- An unknown stage name or event name is refused, not logged as off-graph. Off-graph means a known stage reached by a disallowed step.
- Whole flow = first entry is `start → select` and the log reaches `close-out`.
- Last 5 = the 5 most recent builds by first log time. Clean = zero off-graph steps.
- `check_factory` is imported lazily inside `stage_graph`, so existing dispatch imports don't depend on it.

## Evidence

Tests (written first, then made to pass):
- 18 new tests, 37 in `test_loop_record` (19 existing still pass).
  - Allowed change appends and sets docket stage.
  - Off-graph change appends with reason and sets docket stage.
  - Each of the four events appends and leaves the stage unchanged; unknown event refused.
  - Earlier entries are never rewritten (snapshot prefix check after each call).
  - Docket stage matches last logged stage. A disagreeing docket stage refuses the change.
  - Docket failure writes nothing. Invalid inputs (unknown stage, empty or multi-line text, dead foreman) write nothing.
  - Abandon to `end` is allowed.
  - Graph read from the real factory; abandon rule; events; an invalid factory copy is refused.
  - Tally fixtures: counts 9 builds, 8 whole-flow, 3 off-graph steps in 2 builds, last 5 not clean. A second fixture shows an older off-graph build doesn't break a clean last 5.
  - `tally` CLI output.

Real docket and real `hc` (scratch repo in `/tmp`, removed afterward; `hc get t2j7 --json` read-only):
- `stage` select, off-graph build, `event hold`, review: four lines written, docket stage `review`, `tally` printed `builds with a stage log: 1`, `off-graph steps: 1 in 1 builds`, `last 5 builds clean: no (1 of 5 available)`.
- `docket doc show loop --json` accepts the lines. It lists them under `unknown` and doesn't fail.

Gates (`closeout.py gate sk-xr6.2`, tip `c076720`, all exit 0, from `gates.json`):
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 612 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 612 tests, OK.

## Review notes

- Standards: no open findings. Public names, `update` and existing tests unchanged.
- Spec: every item in the brief's Tickets/Skills list is covered by a test above.
- Risk:
  - Fixed: a module-level `check_factory` import would have made every dispatch script that imports `loop_record` depend on the factory. Moved into `stage_graph`.
  - Open, residual: the docket stage is set before the append. If the append fails after docket accepted the stage, docket is ahead of the log. The next call refuses with a mismatch message until someone fixes it by hand. The window is one local file write.
  - Open, for sk-xr6.4 / close-out: `docket doc show` reports stage-log lines under `unknown`. Nothing in dispatch reads `unknown`, so it's harmless now.
  - Open, by design: one malformed `Stage log` line makes `tally` fail for the whole run.
- Not verified: no real build has run through the wired log yet (sk-xr6.4).

## Try it

No user-facing change. No preview, walkthrough or design work.

## Remaining work

- None for sk-xr6.2 beyond the coordinator's review and close.
- Discovered work: none filed. Possible follow-ups for the coordinator to file if wanted: the docket-stage/log two-step window (sk-xr6.4 may want a repair command), and whether `tally` should skip malformed lines.

## Commits

- `c076720` feat(sk-xr6.2): append-only stage log in the loop record

## Test sessions

None started. No terminals were created, killed or sent to, except the coordinator report. `docket` ran in scratch repos only, plus read-only `docket show` on the real repo. The commit hook ran `docket check`. No `question`, `hold`, `release`, `go` or `stage` was run on the real repo.
