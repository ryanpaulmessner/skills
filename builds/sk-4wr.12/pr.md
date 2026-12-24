## Summary

```diff
 ask.py: look up open asks for <ticket>
   docket stalled → skipped reads
+  global "Pull request read skipped." and git lists no github.com remote
+    → no forge to read; continue
   other pull-request skip → refuse (unchanged)
```

Tickets: sk-4wr.12 (found by pair trial check 4, sk-4wr.8)

Docket gives the same skipped read for a repo with no forge and for a failed GitHub read, so git's remote list tells them apart.

## Evidence

- **Before:** trial check 4 (2026-12-17 15:22 UTC, scratch Pi pair, chat closed): the coordinator got the build's question, `ask.py question` refused with `Pull request read skipped.`, no question filed. Both new CLI tests failed the same way.
  **After:** 12 ask tests pass (one write across two calls, non-GitHub mirror, refusal with HTTPS origin or SSH upstream). Check 4 rerun 15:31 UTC with this branch's ask.py: chat closed, the build's question became exactly one open docket question for its ticket.
- Real bogus GitHub origin: `ask.py question` still refuses, nothing filed.
- `python3 scripts/check.py`: 0 errors. Dispatch unit tests: 460 OK.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Dispatch

Questions, steps and close-out share this lookup. Any github.com remote keeps the old refusal; a failing `git remote` also refuses.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
