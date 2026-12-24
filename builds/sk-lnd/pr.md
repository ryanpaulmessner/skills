## Summary

When `hc send` refuses a build's question before delivering it, the build writes the question to a file, sends only that file's path, and waits for the answer. Before this, it could go ahead on its own. The rule is in the builder's worker file, next to the ordinary retry rule, and takes precedence over it for questions.

```diff
 factory/workers/builder/worker.md
+- question send refused → write <worktree>/builds/<ticket>/question.md, send "[<ticket> question] <path>", wait;
+  path-only send refused too → stop and wait
-- report or question send refused → retry every 3 minutes, up to 20 times
+- all other refusals → retry every 3 minutes, up to 20 times
 skills/dispatch/SKILL.md
+  a question path from a build → read the file
```

Tickets: sk-lnd

## Evidence

- **Before:** the regression, which reads the actual launch prompt, failed with `0 != 1`: the rule wasn't in the prompt.
- **After:** it passes. The rule appears once in the prompt and isn't repeated in the rendered brief. The fix-round test still passes.
- Gates at 72b4f3c: `scripts/check.py` and the dispatch suite on both Pythons all pass.

Not exercised: a live refusal, and whether agents follow the rule. No Try it: it acts only when a send is refused.

## Merge Danger

**Door:** two-way

**Blast Radius:** build prompts

Every new build's prompt changes by two lines.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
