# sk-vpo report: round renders the recorded design pick

Status: complete. Branch `fix/sk-vpo-design-round`, commit `a651bc2` (on top of `e6353dd`). Not pushed; no PR.

## What changed

- `skills/dispatch/scripts/launch.py`
  - `prepare_round` passes the loop's `Design` lines to `render` when `round --from` is used.
  - `render(..., design=None)` sets `## Design` from those lines and no longer carries the previous brief's section. A fills file whose `## Design` disagrees with the loop is refused (`fills disagree with loop.md`), before anything is written.
  - Legacy records with no Design line keep the old carry behaviour.
- `skills/dispatch/scripts/test_launch.py`
  - `live_build` takes an optional `design=` (default `NONE`, so existing callers are unchanged).
  - New `test_round_renders_the_recorded_pick`: launch with a pick, record a new pick with `design`, `round --from` succeeds, `brief-r2.md` carries the new pick, and the loop has only the new Design line.
  - New `test_round_refuses_fills_that_disagree_with_the_recorded_pick`: stale fills Design is refused; loop and brief are untouched.
- `skills/dispatch/launch.md`: the Fix round paragraph now says Design comes from `loop.md`'s Design lines and that `## Design` is left out of the findings file.

## Red before green

With only the new test in place, `round --from` failed with exit 2:
`no matching current approval on demo-q-1; ... round rolled back`. The brief's quoted message was "wrong Design question/proposal/option"; the wording in the code is different, but the cause is the same. The carried-over old pick was checked against the new question.

## Evidence

- New tests pass after the fix. `test_round_refuses_fills...` passed after one test-setup fix (the design label and `QUESTION` had to be set before launching with a pick).
- Design and round subset: 50 tests, one error (`test_stuck_review_round_launches_newest_fable`, `ModuleNotFoundError: loop_record`). It is pre-existing: it fails the same way on the untouched baseline when run as a package module. The full discover run, from `scripts/`, passes it.
- Full suite, Python 3.14, `python3 -m unittest discover -s skills/dispatch/scripts`: 718 tests, OK.
- Full suite, Python 3.9 (`~/.local/bin/python3.9`, same as the brief's `uv run --python 3.9`): 718 tests, OK. The first `uv run` attempt ran past my bash timeout because it came after the 3.14 suite in the same call, not because of a failure.
- Closeout gate record (below) also passes at `a651bc2`.

## Review notes

- Standards: the change is small and follows the existing `render` and `replace_design` patterns. The one comment explains why the loop wins over fills.
- Spec: the brief's goal is met. `round` uses the recorded pick. The first brief's Design from fills is unchanged. The approval checks in docket and `check_approval` are untouched.
- Risk: the loop lock still covers the read and rewrite in `prepare_round`, and `design` writes under the same lock. No change to wire formats, public APIs or shared config. Specified picks are still refreshed from docket at start, so a stale quote in fills is replaced, not carried.
- Open (residual, existing behaviour): a legacy record with no Design line still carries the previous brief's `## Design` on `round --from`. That is the old behaviour and there is no pick to check it against. Start already treats such records as `None` and does not validate the carried text. Not changed here.
- Open: `round` without `--from` still leaves `## Design` as a blank for the operator to fill by hand. That path is unchanged and its test (`test_round_can_gain_an_approved_pick`) relies on it.

## Remaining work

None in scope. Discovered (for the coordinator to file, not created here):
- `test_stuck_review_round_launches_newest_fable` imports `loop_record` and fails when run as `skills.dispatch.scripts.test_launch`. It passes under discover from `scripts/`. A test-import fix would be a separate ticket.

## Commits

- `a651bc2` fix(sk-vpo): round renders the recorded design pick

## Final gate output

Recorded with `closeout.py gate sk-vpo` from ~/dev/utils/skills, run in ~/dev/utils/vpo-design-round, at HEAD `a651bc2`:

```
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vpo \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py')
```

Result: `check_gate sk-vpo: ok`, `gates fix/sk-vpo-design-round: ok`, exit 0.

Individual outputs:
- `scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- unittest (3.14): Ran 718 tests, OK
- unittest (3.9): Ran 718 tests, OK
- verify-factory-stage-log: no rule breaks

## Try it

Not applicable: no user-facing change (Design: None). No preview, walkthrough or recording.

## Ticket and scope

Tickets untouched (no status changes, no new tickets). No `docket` question, hold, release or go. No child sessions started. No pushes, PRs or merges. Scope held to `launch.py`, `test_launch.py` and `launch.md`.
