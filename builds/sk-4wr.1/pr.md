## Summary

A small, tested model of how one instruction passes from the chat session to the coordinator loop. Nothing uses it at runtime yet; the later tickets of epic sk-4wr build to it.

```text
New ──save──▶ Pending ──wake or reconcile──▶ Acting ──submit──▶ Acting(submitted) ──verify──▶ Done
                 ▲            │ blocked           │ stop, stale approval or crash
                 │            ▼                   ▼
                 └─reconcile── Paused ◀───────────┘      Paused ──reconcile, already submitted──▶ Done
```

- `handoff_model.py`: the transition table as data and a pure `step(state, event)` that returns the new state and the effects.
- `test_handoff_model.py`: explores every ordering of up to 10 events for six kinds of action (start, send, push, merge, install, ask): 1,015 distinct states, no rule broken.

Six rules are checked, each with a deliberately broken table that the explorer catches:

| Rule | Broken variant caught by |
| --- | --- |
| A duplicate wake never repeats an effect | `save wake submit wake` |
| A pending stop wins over every later operation | `save wake stop submit` |
| A merge needs approval for the current head | `save approve wake new_head submit` |
| An interrupted write is looked up before any retry | `save wake crash wake` |
| Both roles wanting one decision file one ask | `chat coordinator` |
| A lost wake delays an instruction, never drops it | `save lost reconcile` |

What the model added to the design in `builds/sk-rep/plan.md` (the plan's table was too coarse to hold these):

- Attempt, submission and verification are three separate points; only submission can cause an effect, and a wake never submits.
- Stop and the approved head are checked again at submission, not only when the attempt starts.
- A crash goes to Paused, and only a lookup of what already happened can requeue or finish it.
- The periodic safety scan runs the same checks as a wake.

## Evidence

- **Before:** the handoff existed as a table and two charts in a design document, with a note that a formal check was recommended.
  **After:** `python3 -c 'import test_handoff_model as t; print(t.explore(t.TABLE))'` in `skills/dispatch/scripts` prints `(1015, {})`: 1,015 states, no violations. Each of the six broken variants fails with the shortest trace shown above.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 302 tests pass, also under Python 3.9.

**Not verified:** real locking, real remote lookups and real concurrency. The model covers one instruction, one decision and one round up to 10 events; it is a bounded check, not a proof that reconciliation always eventually runs.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

Two new files that nothing imports.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
