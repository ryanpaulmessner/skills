## Summary

Several coordinators can share one repo: only the repo coordinator merges, in the order the owner approved, and close-out, sync and launch never change the main checkout's Git state at the same time. Skills part (6) of docket's epic-coordinators spec.

```text
initiative coordinator, after Approve
  closeout.py hand-over <ticket>      note on the ticket pins URL + head; hc send to the repo coordinator if live
  closeout.py approved                 refused in a scoped session (says: hand-over)

repo coordinator
  closeout.py queue                    approved builds in approval order (own + handed over)
  closeout.py queue --gate             base + each head in turn, cumulative, in detached worktrees
    pass  -> prints the pinned gh pr merge command (coordinator runs it)
    fail  -> note + log on the ticket, hc send to its initiative coordinator (or the repo coordinator)
  records-only pull requests           approved --pull, outside the queue
  retire of an ended initiative's build  works as before, no self-notice, README reminder at epic close

one Git lock per checkout (bounded wait, clear message)
  publish, retire sync, records, sync-main.py, launch prepare/start
  gates and stop requests never hold it
```

Queue states, events and effects are one table in `merge_queue.py`.

## Evidence

- **Before:** no `queue` or `hand-over`; a scoped session's `approved` printed a merge command; sync and launch ran through a concurrent close-out.
- **After:** scratch repos with real Git and fake `gh`, `docket`, `hc`: two handovers plus a repo build came out in approval order, not handover order, one nanosecond apart. A head that passes alone but fails with the one before it was sent back with its log, and the next head was gated without it. Two close-outs started together serialised. A real `instruct.py new --stop` issued while a gate ran went through at once and stopped the push.
- A review regression test covers approvals or gates changing during a trial: no merge commands are printed then.
- `python3 scripts/check.py`: 0 errors. Unit tests: 438 pass, also under Python 3.9.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

Every coordinator's publish, retire, records, sync and launch now take the Git lock. A second coordinator waits up to 5 seconds, then is refused with "retry". Approval order is read from docket's local approval receipt (`.git/docket/approvals/...`, read only) until docket-qd0 adds `approved_at` to `docket pull show`. A missing or malformed receipt refuses the queue, not the solo `approved` path.

**Not verified:** a real queue run with two real initiative coordinators; live forge and owner approvals.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
