## Summary

After you send research back, the coordinator's wake (`go-state.py`) lists it under `send_back`, with the ticket and review question ID, so the coordinator sends a fix round. Before this change it showed the old report as unreported, waiting for review again. Docket's stalled board and `ready --go` don't carry the verdict, so go-state reads `docket question ls`, and only when a report is a candidate.

```diff
 go-state.py (current stalled board and legacy path)
   unreported candidates
+    latest review answered send_back after the report was written
+      → send_back: [{id, question}]; removed from unreported
   needs_attention (turn_ended)     unchanged
   a newer fix-round report         still unreported, until it goes to review
```

Tickets: sk-tyn

## Evidence

- A scratch docket with a seeded send-back verdict shows `docket stalled --json` listing the ticket as `needs_attention` turn_ended and also as `unreported` for the old report, with no verdict. `ready --go` says `turn_ended`. Only `question ls` has `decision: "send_back"`.
- **Before:** both go-state paths returned the old report in `unreported`.
- **After:** both paths return `send_back: [{"id":"test-1","question":"test-q-…"}]` and `unreported: []`. All 54 go-state tests pass. They include a newer report and a superseded verdict, both still reportable.
- Gates at fc9c2e0: `scripts/check.py` and the dispatch suite on both Pythons pass.

A newer report is told apart from the reviewed one by its modification time, because docket's verdict doesn't name the report it reviewed. Docket's coordinator is filing a ticket for the board to carry the verdict and its question ID.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinator wakes

The new key is optional, and the existing rows are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
