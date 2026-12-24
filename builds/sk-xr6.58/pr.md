## Summary

A hold that waits for a repo the owner has parked no longer comes back as stale every hour, and `go-state.py` lists it under `ready_to_resume` when docket says the repo has returned. Coordinators may not ask for a parked repo's return, so until now the only move was to re-record the same hold every hour (sk-zss.5, waiting on form-engine, 2026-12-21).

Docket shipped the hold target this needs (docket-nwi.39): `docket hold <id> --waits-on parked-repo:<main checkout>`. Docket keeps such a hold from expiring and reports it in `docket stalled --json` under `parked_holds`. This change reads that.

```diff
 go-state.py
+  parked_holds from docket stalled --json
+    never turned into a stale or model-limit row, whatever the reason text says
+    ready_to_resume: {id, parked_repo} only when docket sends ready_to_resume: true
 go-queue.md → Hold
+  waiting for a parked repo: --waits-on 'parked-repo:<path from docket coordinator --json>', recorded once
```

- `go-state.py` neither releases the hold nor reads Herdr; docket decides when the repo is back.
- A hold whose reason starts with `limit:` can no longer be mistaken for a model-limit hold when it is a parked-repo hold.
- `ready_to_resume` keeps its `id` field, which `recheck.py` reads.

## Evidence

Nothing to try by hand: coordinator tooling output.

- **Before:** `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_returned_parked_repo_hold_is_ready_to_resume` returned no `ready_to_resume` row, and `GoStateTest.test_old_parked_repo_hold_does_not_go_stale` produced a stale row for a `limit:` reason.

  **After:** both pass, plus a test that a duplicate-ask diagnostic docket reports still shows under `stale_holds`.

- Live read on 2026-12-21: `docket stalled --json` lists sk-zss.5 under `parked_holds` (form-engine), and this branch's `go-state.py --grants` gives `stale_holds: []` and no resume row while form-engine stays parked.

Not verified: the return signal from a real unpark.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator's `go-state.py` and stop hook read `stale_holds` and `ready_to_resume`; the change only removes parked-repo holds from the stale list and adds a resume row docket confirms.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
