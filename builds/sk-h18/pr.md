## Summary

Work can now wait on a model's usage limit reset as a hold of its own. Until now, a ticket waiting for Pi to reset needed a `--waits-on owner` hold. That hold put a step in the owner's Your steps asking for something he can't do. A plain hold recorded `rescope`, and the stop hook then flagged the reviewed build as unreported.

```text
launch.py hold-limit <ticket> <provider/model|agy:model> [--reason …] [--until RFC3339]
  mark the model in limited.json (if not already marked)
  docket hold <ticket> --reason "limit:<model> <note>"    # no owner step

go-state.py
  hold reason "limit:<model>", model still marked   -> limit_holds   (waiting: not stale, not unreported)
  mark expired or reset-limit cleared it           -> ready_to_resume (+ stale_holds, limit_cleared: true), board: work
  limited.json unreadable while a limit hold exists -> exit 1 (unknown)
```

It needs no docket change. `docket stalled` already counts the ticket as `held` with that reason. `models.md` and `go-queue.md` say to use `hold-limit` when the owner chooses to wait for a reset.

Tickets: sk-h18

## Evidence

- **Before:** sk-81o, sk-0zu and sk-p8u, all held to wait for a Pi reset. With a plain hold, the stop hook answered `Unreported builds: sk-81o`. With `--waits-on owner`, three open `sk-s-hold-…` steps appeared in the owner's Your steps.
- **After:**
  - New tests in `test_model_fallback.py` (parsing, explicit `until`), `test_go_state.py` (active, expired and unmarked limit holds on the legacy path and the docket board path, plus a corrupt `limited.json`) and `test_launch.py` (`hold-limit` validation, scope, failure, and keeping an existing mark). Each failed first, then passed.
  - Scratch repo with real `docket`:
    1. `hold-limit` held the ticket and created no step.
    2. While the model was marked, go-state listed it under `limit_holds` with no stale or unreported entry.
    3. After `reset-limit`, go-state reported `ready_to_resume` and `board: work`.
  - Full suite, Python 3.9 and `check.py` pass (gates).

Not verified: live wording sessions for the `models.md` and `go-queue.md` lines. The owner holds those until a Pi model resets.

## Merge Danger

**Door:** two-way

**Blast Radius:** small. `go-state.py`'s hold handling for coordinators in every repo changes only for holds whose reason starts with `limit:`. Every other hold is handled as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
