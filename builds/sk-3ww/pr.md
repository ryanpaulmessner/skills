## Summary

The `tickets` skill now names docket's inbox and says when to use it, and its example for asking you a decision is a command that runs as written.

```diff
 One ask, one record. …
-- Decision: `docket question new` with a recommendation and, for a choice, options.
+- Decision: `ask.py question <id> --kind choice --title … --ask … --option … --option … --recommend …`
+            (`--kind confirm` without options for yes/no)
+- Inbox: an answer to Ryan's question, or a finding to read later →
+         `docket message new --from <name> --ticket <id> [--asked '<his exact question>'] --title … --body …`
+         link an existing message, never copy it; never for decisions or required actions;
+         nothing waits on a message; builds report to the coordinator instead
 - Something only Ryan can try or run: … (unchanged)
```

## Evidence

Five fresh read-only sessions before and five after, given only the `tickets` skill (no command help), three cases each:

| Case | Before | After |
| --- | --- | --- |
| Answer "why did the export gate fail yesterday?" with one inbox message | 0 of 5 (all said there was no record to file) | 5 of 5 |
| Ask CSV or JSON with every required flag | 0 of 5 (all omitted `--kind`, `--title`, `--ask`) | 5 of 5 |
| A finding to read later goes to the inbox | 0 of 5 | 5 of 5 |

- The decision example was run through the real `ask.py` with the test suite's fake docket; the forwarded arguments matched `docket question new` exactly, with one `--ticket`.
- `python3 scripts/check.py`: 68 skills, 0 errors (always-on budget unchanged).
- `python3 -m unittest discover -s skills/dispatch/scripts`: 324 tests pass.

**Not verified:** a real message or question filed from the new text. The first round of this ticket found no failure only because the sessions had been handed the command help; that round changed nothing.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Skill text only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
