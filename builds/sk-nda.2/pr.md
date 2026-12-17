## Summary

One rule for interview questions when the owner is not in chat, stated once in `tight-spec` and pointed to from `flow`. `grilling` is an adopted skill and stays byte-identical.

```diff
 tight-spec §3 Interview
-  One question at a time.
+  In chat, ask one question at a time. For grilling, keep its live rounds.
+  Docket rounds: outside chat, file ONE text question whose ask numbers the
+  independent questions with a recommendation each; dependent questions wait.
+  Build sessions send the round to their coordinator.
 flow
-  Spec interviews and grilling stay conversational.
+  Live spec interviews and grilling stay conversational. Outside chat, send each
+  round as one docket question (see tight-spec §3).
```

Also carries the coordinator's pending ticket and question records from the main checkout (sk-nb2 closed on the owner's acceptance, sk-nda.3 filed, five answered questions, briefs and loop records for the seven builds launched today).

## Evidence

- **Before:** neither skill said how to file a round outside chat (sk-os0 asked for it against foreman cards, which no longer exist).
  **After:** `rg -n 'docket question' skills/tight-spec skills/grilling skills/flow` shows the rule at tight-spec:54 and the pointer at flow:51; `git diff main -- skills/grilling` is empty.
- `python3 scripts/check.py`: 68 skills, ~2468/2500 tokens, 0 errors. `docket check`: valid.

**Not verified:** no fresh-agent runs and no live question was filed with the new wording; the check was a read of before and after.

## Merge Danger

**Door:** two-way

**Blast Radius:** interviews

Skill text every spec interview loads; live interviews are worded to behave as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
