# sk-4wr.1 — instruction handoff model

Commit `6f50b54e8150f14d3bb3787fb69a839161003927` on `feat/sk-4wr.1-handoff-model`. Only `skills/dispatch/scripts/{handoff_model.py,test_handoff_model.py}` added. No runtime callers, no publication, no terminals started. Ticket in progress for coordinator verification and close.

The state-machine-skeleton principle put guard priority and effects in a transition table, with frozen state and a pure `step`. The explorer checks all interleavings through **10 inputs**, 12 event kinds, six initial actions (start, send, push, merge, install, ask). BFS checks each edge before pruning equivalent suffixes by state plus outstanding interruption/lost-wake flags. **1,015 distinct augmented states, zero violations** (`cd skills/dispatch/scripts && python3 -c 'import test_handoff_model as t; print(t.explore(t.TABLE))'` → `(1015, {})`). This is bounded, not an unbounded liveness proof. Reconciliation must eventually run and obtain a definitive read.

## Design changes found

No change to writer B or the five phases. The proposed table compresses these boundaries; the model makes them explicit. These are counterexamples to weaker interpretations, not observed failures of live code. Each trace is asserted against a broken table variant:

- `start: save wake submit wake` — replaying Acting repeats the start. Split attempt, submission and verification; retain submission truth until verified. Wakes cannot submit.
- `start: save wake stop submit` — the note can precede the stop handler. Checking only at attempt loses. Make the note binding immediately and serialize the final check with submission, as required by §2. A submitted action can still finish.
- `merge: save approve wake new_head submit` — approval at attempt is insufficient. Compare with the current head at submission; pause on mismatch, then require new approval and checks.
- `ask: save wake crash wake` — returning directly to Pending retries without lookup. Crash goes to Paused; reconcile looks up the result before requeue. `save wake submit crash reconcile` instead verifies the existing result and records evidence without filing again.
- `chat coordinator` — independent filing creates two records. Represent §1's locked check-and-file as one atomic input per source for the same decision. The second reuses the first.
- `start: save lost reconcile` — a wake-only Pending row strands the ID. The safety scan runs the same checks as delivery, even without a notice.

Scope: one ordinary instruction, one decision, one round. The stop note is an environmental blocker, not a second modeled instruction. Identity checks, interrupt/hold confirmation, resume, real locking and remote lookup implementation are outside this proof. A successful reconcile includes verification where a result exists; uncertain reads cannot authorize retry.

## Review against 408db5840077fcb735f4d3eabf02a51c5c7def43

- Standards: ready. Table and pure executor, standard library, no shared script edits. No open findings.
- Spec: ready. Six separate invariant tests plus six mutations with exact shortest witnesses. Focused red tests caught missing reconciliation, crash recovery, guards and the Acting stop handler; fixed before commit. Positive traces verify all five operations, fresh approval and both crash windows. No open findings.
- Risk: ready. Level 4 assertion over tracked `skills` and `scripts` references returned `['skills/dispatch/scripts/test_handoff_model.py']`; isolated startup passed on both interpreters. No runtime integration. Declined to judge real concurrency or storage guarantees: this ticket models them, it does not implement them.

## Final gates

- `nice -n 19 python3 scripts/check.py` and `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors` each.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 302 tests in 132.393s`, `OK`.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 302 tests in 127.053s`, `OK`.
- Focused suite: 17 passed. `python3 -I skills/dispatch/scripts/handoff_model.py` and uv 3.9 equivalent exited 0. No isolated importer list change needed.
- Main checkout `docket check`: valid, no errors, 28 legacy skipped; final warnings `sk-c7q: claimed, nothing running`, `sk-f20: claimed, nothing running` for coordinator attention. No remaining work in this build. Pre-existing untracked `.pi/` untouched.
