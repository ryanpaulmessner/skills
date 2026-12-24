## Summary

A model or harness question now holds only the tickets it decides, through a hold linked to the question, which docket releases when the question is answered. Before, coordinators read "an open question counts as waiting on Ryan; never add an owner hold" as covering unrelated tickets. They held approved work with free-text reasons that nothing ever released.

```diff
 go-queue.md  Hold
-  An open pull request, question or step counts as waiting on Ryan. Never add another or an owner hold.
+  An open pull request, question or step on that ticket already counts as waiting on Ryan.
+  Model or harness question: hold only each ticket whose launch depends on it:
+    docket hold <id> --reason "<plain words>" --waits-on <question id>
+  never --waits-on owner or an unlinked reason; never hold unrelated Go tickets; launch the rest
 SKILL.md  Owner asks, models.md  all-limited paragraph: same rule
 model_fallback.choose()  "no unlimited fallback" message adds the per-ticket hold command
```

Tickets: sk-flt

## Evidence

Nothing to try by hand: coordinator guidance plus one message.

- **Before:**
  - In another repo on 2026-12-18, a harness question on a parent ticket left 6 to 8 approved tickets idle for about 1.5 hours. They were held with free-text reasons, not linked to the question, so neither answering it nor restoring the sign-in released them.
  - Live writing-for-agents Pi sessions (`anthropic/claude-sonnet-5-5`, harness question on an epic, four Go tickets): 0/5 placed a linked hold. All five read "never add an owner hold" as forbidding it.
  **After:** 5/5 held only the affected ticket with `--waits-on <question id>` and launched the other three.
- A real `docket` scratch repo: a hold with `--waits-on <question>` marks only that ticket `waiting_on_you`, and docket deletes the hold when the question is answered.
- Tests:
  - `test_harness_question.py`: with an open question on A, B stays launchable and launches on the next unlimited model.
  - `test_choose_no_unlimited_fallback_scopes_hold_to_ticket`: failed before the change, passes after.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python (563 OK) and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Coordinator guidance and one message suffix. The existing message prefix is kept for callers.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
