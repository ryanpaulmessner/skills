# sk-ko3 report: Go'd wayfinder map tickets are the map session's, not build pickups

Status: complete (not partial). Branch `fix/sk-ko3-map-pickup` in `~/dev/utils/map-pickup`, HEAD `0bf919e`.

## What changed
- `skills/dispatch/scripts/go-state.py`
  - `map` is an accepted pickup.
  - An `unclaimed` or `waiting_for_slot` row with a `wayfinder:*` label is reclassified as `map` (label fallback until docket-pvj ships). This also covers the map epic, which carries `wayfinder:map`.
  - `map` rows are listed under a top-level `map` key (`[{id, title}]`), only when non-empty. They are never work, never count toward `board`, and are never `go_outside_queue`.
  - The outside-queue scan skips `wayfinder:*` tickets.
  - Non-list `labels` fail closed (exit 1).
- `skills/dispatch/scripts/test_go_state.py`: `ticket()` takes `labels`; 4 new tests (map pickup, label fallback for `unclaimed` and `waiting_for_slot`, map epic not stalled or unclaimed, wayfinder go mark not outside queue).
- `skills/dispatch/go-queue.md`: one bullet in Build. Map pickups are the map session's; until docket-pvj ships, hold with `--waits-on <map id>`, never `--waits-on owner`.
- `~/.claude/hooks/stalled-go.py`: not changed (see residual risks).

Commits:
- `86d2ace` fix(sk-ko3): keep Go'd wayfinder map tickets out of build pickup
- `0bf919e` docs(sk-ko3): say map pickups are the map session's in go-queue

## Evidence
- Red first: before the change, 5 of the new or updated tests failed (3 failures, 2 errors).
- After the change: `test_go_state` 49/49 OK.
- Read-only probe against the real docket: `docket stalled --json` reports no map ticket as `stalled`. Map children sk-0kq.4 to .6 are `held` with holds `waits_on: sk-0kq` (an open epic), so they are waiting, not stale.

## Review notes
- Standards: no findings. The diff is additive; existing output shapes are unchanged unless `map` is non-empty.
- Spec: all four Done-when tests are covered. Decision: the brief lists four labels, but the map epic carries `wayfinder:map`. I classify any `wayfinder:*` label as map, and the map epic is covered by a test.
- Risk: the `map` key is additive JSON; consumers ignore unknown keys. No public API or shared config change. Bad label data fails closed (exit 1), not as empty.
- Unverified: the stall hook end to end. I did not run `~/.claude/hooks/test_stalled_go.py`. `stalled-go.py` still reads `docket stalled` directly, so a stalled map ticket would show there.

## Residual risks and open questions
1. Real docket today labels the map children `held`, not `unclaimed`, so the label fallback does not cover them. They stay under their holds (waiting on sk-0kq), so they are not stale. docket-pvj is the real fix.
2. On the board path (when docket supplies its own board fields), go-state does not reclassify map rows and emits no `map` key. If docket's board lists a wayfinder ticket in `go_outside_queue`, it passes through. That is docket-pvj's side.
3. `stalled-go.py`: if docket ever marks a map ticket `stalled`, the hook's "Stalled Go tickets" section lists it, and go-state cannot filter that. Not changed, since go-state's output is clean today.
4. Coordinator decision: `finished_epics` will list the map epic sk-0kq once all its children close. That is the map's close-out, outside the brief's list, so I left it.

## Try it
None: no user-facing change (no preview, no walkthrough). Owner and URL: n/a.

## Gates
Run in `~/dev/utils/map-pickup` at HEAD `0bf919e`:
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 602 tests, OK
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 602 tests, OK

Recorded with `closeout.py gate sk-ko3` (three `--gate` values in that order): `check_gate sk-ko3: ok`, `gates fix/sk-ko3-map-pickup: ok`.

## Test sessions
None started. No `hc kill` needed.
