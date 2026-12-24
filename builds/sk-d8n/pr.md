## Summary

```diff
 chat.md › Answer from records
   … Name missing evidence instead of waiting for a build.
+  A read that fails or says unavailable is unknown: say which read failed and why;
+  never report it as a no.
```

Tickets: sk-d8n (lesson)

On 2026-12-17 owner chat told the owner PR 151 had no approval. It had one; `docket pull show` said "unavailable" because GitHub's GraphQL rate limit was spent.

## Evidence

- **Before:** `test_owner_chat_reports_failed_reads_as_unknown` fails: the rule lacks the failed-read sentence.
  **After:** it passes. `python3 scripts/check.py`: 0 errors; dispatch unit tests pass.

## Merge Danger

**Door:** Two-way

**Blast Radius:** owner-chat

One sentence in the prompt every chat turn loads.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
