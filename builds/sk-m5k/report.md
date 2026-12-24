# sk-m5k report: brief and start a coordinator --self build under docket's coordinator state

## What changed

Commit `f5b3616` on `fix/sk-m5k-self-brief` (base `9bec206`), three files:

- `skills/dispatch/scripts/launch.py`: `LIFECYCLE` gets `('coordinator', 'adopt'): ('coordinator', 'adopt')`. This was the real cause: docket reports `state: coordinator` for an `Author: coordinator` loop, and `adopt` had no row for it, so every `--self` brief refused with `already attempted`. A comment lists docket's loop states.
- `skills/dispatch/scripts/test_launch.py`: the fake docket can now read state from the loop file on disk (`DOCKET_LOOP=1`), using the rules probed below, so `brief` then `start` runs against changing state. Four new tests (listed under Evidence).
- `skills/dispatch/launch.md`: the `--self` hand-off sentence says earlier brief and report stay as earlier rounds.

## Decision: old documents

`adopt` keeps existing `brief.md` and `report.md` untouched and writes the next pair. It uses docket's own `doc path --next` naming, which already returns `brief-r2.md` / `report-r2.md` when `brief.md` and `report.md` exist. Why this over refusing:

- It needs no file moves and no hand edits, and it matches docket's round numbering.
- The existing-name guard stays. If docket ever returns a name already on disk, `brief` refuses with `existing build documents` and writes nothing (tested).

I could not reproduce the `existing report` / `existing build documents` refusal the ticket describes for docket-6wr. With the current docket, `doc path brief|report docket-6wr --next` returns `brief-r2.md` / `report-r2.md`, which do not exist. The ticket's refusal may come from an older docket or the state bug.

## LIFECYCLE check against docket states

Probed with `docket doc show loop --json` in scratch repos (writes only under /tmp) and across the loops on disk:

- `coordinator`: `Author: coordinator`. Mismatch. Fixed.
- `prepared`: no Launch or Terminal. Matches (`prepared` rows).
- `launched`: Launch or Terminal, no Round HEAD. Matches.
- `launched` also for `Launch: attempted` with no Terminal. Matches the legacy parse.
- `round prepared`: Round HEAD, no Terminal. Probed directly; matches the `round prepared` rows.
- `round launched`: Round HEAD and Terminal. Matches.
- `checking *` phases: never persisted by docket. They exist only inside one locked call. No change.

Only `coordinator` was a real mismatch. No other row changed.

## Evidence

Tests (all pass):

- `test_brief_self_build_under_docket_coordinator_state`: docket state `coordinator`, `brief` then `start` runs `t9` in the existing worktree. HEAD, status and diff unchanged.
- `test_brief_self_build_keeps_earlier_documents_as_earlier_rounds`: earlier `brief.md`/`report.md` present, docket names `-r2`. The new brief is `brief-r2.md`; the earlier files are byte-identical; `start` runs with the new brief.
- `test_brief_refuses_when_docket_names_an_existing_document`: guard; loop and brief unchanged.
- `test_docket_state_plain_self_build_still_refuses_start`: `start` on a `coordinator` loop still refuses.
- `test_docket_state_brief_refuses_a_build_that_was_not_self`: non-self build still refused under docket state.
- Legacy parse: the existing `test_brief_turns_self_build_into_a_started_build_in_place` and `test_brief_refuses_a_build_that_was_not_self` pass unchanged.
- Fail-before-fix check: with the LIFECYCLE row removed, the three coordinator-state tests fail (`already attempted`). Restored after.
- Full `test_launch`: 190 tests OK.

Not verified: the real docket-6wr. The brief's end-to-end step (t2j6 runs `brief` and `start` on docket-6wr) is still open for the coordinator. I did not run `brief` or `start` against the real repo.

## Review notes

Review done inline in this session, no subagents.

- Standards: the change follows the existing `LIFECYCLE` table. No new abstraction. No findings.
- Spec: covers all four bullets in the ticket and the old-document choice. No findings.
- Risk: loop record writes and the lock are unchanged; `adopt` still rewrites once under the lock. No wire format, public API or shared config changed. The only new behavior is the `coordinator` adopt row. No Critical or Important findings.
- Open, not fixed (discovered work): 271 `builds/*/loop.md` under `skills/` have no `# Loop:` header. Docket errors on them, and `loop_record.read` raises instead of using the legacy parse. They are finished builds and do not block the self hand-off. Worth a lesson ticket in the coordinator's repo, not created here.

## Gates

Run at HEAD `f5b3616` with `closeout.py gate sk-m5k`. Record at `builds/sk-m5k/gates.json` (tip `f5b3616baa0c6366df14a02726eeaa07019b330f`):

1. `python3 scripts/check.py`: exit 0 (68 skills, always-on ~2469/2500 tokens, 0 errors)
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: exit 0
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: exit 0 (677 tests, OK)

`closeout.py gate` printed `check_gate sk-m5k: ok` and `gates fix/sk-m5k-self-brief: ok`.

## Try it

None. Nothing a user sees changes (Design: None). No preview, no walkthrough.

## Sessions

No child sessions, no `hc` terminals started. Nothing to `hc kill`.
Scratch probe repos under `/tmp/sk-m5k-probe2` and `/tmp/sk-m5k-probe3`, read-only against real docket doc commands. Nothing was changed in the real docket repo.

## Remaining work

- Coordinator: run `launch.py brief docket-6wr --from <fills> --model anthropic/claude-opus-5-5`, then `start`. Expect `brief-r2.md` and `report-r2.md` in `builds/docket-6wr/`; the existing `brief.md` and `report.md` stay.
- Tickets: left unchanged here.
