# sk-k1q — ready for coordinator review (pre-query round)

Branch `chore/sk-k1q-agree-with-docket`, commit `aac975a3265e69f3feaa349c5c092e01fb33ab3c`. No push, PR, child terminals or browser work. Ticket in progress; keep the query migration tracked. Only the pre-existing `.pi/` is untracked.

## What changed and why

`go-state.py` now reports a confirmed closed wait target immediately. Only rescope gets an hour. An unresolved ticket is not a closed one: like an inconclusive ask it remains waiting. Duplicate asks and owner holds beside reviews still surface immediately. An open descendant marks every ancestor unfinished, including through closed intermediates; the JSON count is still direct children.

Docket source inspected read-only at `f540d6c737802df2c8f1a4046bb102120f7c8c10`, under `crates/docket-core/src/`:

- `stalled.rs:54,95–97`: `const RESCOPE_GRACE: jiff::SignedDuration = jiff::SignedDuration::from_hours(1);` and `if hold.waits_on == "rescope" && let Ok(at) = hold.at.parse::<jiff::Timestamp>() && now.duration_since(at) > RESCOPE_GRACE`. This is the stall rule, not a general stale-holds query.
- `repository/store/holds.rs:270–276,294`: `if (valid_id(&hold.waits_on) || ask_id(&hold.waits_on)) && target.is_none() { return Event::Keep; }`, `else if target == Some(Status::Closed) { Event::TargetClosed }`, `(self.evidence(id, hold, target.map(|(_, status)| status)) == Event::Keep)`. No time test for target closure. This also exposed the missing-target default in Python.
- `repository.rs:403–406,556–557`: `self.open_ticket(id)?; let work = self.work.get(id)?; (work.open_descendants == 0).then_some(work.children)` and `if ticket.status() != Status::Closed { entry.open_descendants = entry.open_descendants.saturating_add(1);` in the ancestor walk.

All five field reads across launch, closeout and go-state call `loop_record.fields`. Laziness protocol: one regex, no schema or field policy moved. The only disagreement was key characters: launch accepted any non-colon, non-LF character; closeout/go-state accepted Unicode word characters and ASCII space only. Chose the latter. Launch alone admitted punctuation (hyphen, dot, slash), whitespace other than ordinary space (tab, NBSP), symbols (emoji) and other non-word characters such as controls. No reverse disagreement. Same delimiter, nonempty values, last match wins. Design-specific matching untouched.

## Evidence and review

Red first: CLI returned no stale hold for a five-minute closed dependency, reported an unresolved two-hour dependency stale, and incorrectly included `root` with an open grandchild. Each now passes. All six malformed-key subtests failed against the extracted launch regex before tightening; these are direct parser tests because none of the CLI consumers requests such keys. The isolated importer inventory failed before launch was wired. Focused CLI checks for parked resume, missing closeout fields and current report recovery, plus parser and isolated imports: 7 passed.

Reviewed `5f90882544c9eac81da9d128280d1143827d2831...HEAD` in session:

1. Standards: ready. Small pure transforms, no new lifecycle, dependencies or writer changes. No open findings.
2. Spec: ready for this round. Fixed both drift cases and the inconclusive dependency mismatch. No new docket calls or changes to reserved PR functions. Separate discovery: `closeout.py:563–573` still prints a direct-child-only retirement notice. Left that user-visible message alone; please track it with hp7.1 rather than treating this board fix as covering it.
3. Risk: ready. Real script tests on both interpreters cover launch → publish → retire → prepare (`test_fix_round`), including appended Report overrides, plus isolated symlink startup. No wire-format or lock changes. No Critical/Important findings open. Deferred query integration and Design/PR validation not judged in this round.

## Final gates

- `nice -n 19 python3 scripts/check.py` and Python 3.9 equivalent: `68 skills, always-on ~2469/2500 tokens, 0 errors` each.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 268 tests in 114.618s` — `OK`.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 268 tests in 99.651s` — `OK`. Same with `-s scripts`: `Ran 5 tests in 0.168s` — `OK`.
- Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`. `git diff --check` clean.

## Later round, once installed

- docket-hp7.1: replace stale holds, finished epics and hidden approvals with one board query; include retirement notice follow-up above.
- docket-hp7.2: use docket verification for Design lines and PR bodies.
- docket-hp7.3: consume loop JSON in all three readers.
- docket-hp7.4: use checkout path from pull show and guard paths instead of inferring them.

For each, test the query with fake docket and retain the older-docket fallback. No Try it: no UI change.
