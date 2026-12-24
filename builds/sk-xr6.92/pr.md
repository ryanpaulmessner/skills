## Summary

Dispatch can now run builds in Claude Code, on your Claude subscription, when the API models are out. On 2026-12-23 every Pi model ran out at once: Anthropic API credit, ChatGPT Sol and Gemini. Six builds stopped in skills and docket. Until now dispatch could start builds only in Pi or agy.

```diff
 model spec            harness
 provider/model        pi
 agy:<model>           agy
+claude:<model>        claude   e.g. claude:claude-haiku-5-5

 launch.py go / restart / round / resume / worker
+  claude: claude --model <m> --permission-mode auto --session-id <uuid> <prompt>
+  resume: claude --model <m> --permission-mode auto --resume <uuid>
+  session id read back from the build terminal's argv
+  messages go as plain hc send (no Pi slash-command typing)
+  before start/resume: record folder trust for the build worktree only
+    (~/.claude.json projects.<worktree>.hasTrustDialogAccepted; never a main checkout)
 factory.yaml x-house.models.fallback
   … openai-codex/gpt-6.2-sol
+  claude:claude-haiku-5-5
+  claude:claude-sonnet-5-5
```

Builds start in auto mode, as you chose on 2026-12-23. Claude Code's classifier and the house hooks in `~/.claude/hooks/` review every action. Builds never start with `--dangerously-skip-permissions` or `bypassPermissions`. A blocked action stops the build like any other build question.

Tickets: sk-xr6.92

## Evidence

- **Before:** `launch.py fallback sk-xki` said "no unlimited fallback", and a `claude:` model was refused as invalid.
- **After:** with today's limits, a new launch with no `--model` picks `claude:claude-haiku-5-5`.
- **Tests:**
  - `restart --model claude:claude-haiku-5-5` starts `claude --model claude-haiku-5-5 --permission-mode auto --session-id <uuid>` in the build's Herdr space and worktree, and records `Restart harness: claude`.
  - A factory worker with `type: claude` gets its configured `--effort`.
  - The session id is read back from a started or resumed build's argv.
  - `/…` text goes to a Claude Code build as a plain message.
  - Claude Code entries are skipped when `claude` isn't installed.
- **Live probe:**
  - Herdr reports a Claude Code terminal as app `claude-code` and exposes its argv with `--session-id`.
  - In a new folder, Claude Code stops on "Trust this folder?" (blocked, permission). You chose that `launch.py` records trust for the build worktree (sk-q-c504017e06f09b25). Tests show it changes only that folder's key, keeps the file's mode and refuses a main checkout.
- **Review:** `builds/sk-xr6.92/review.md`. One gap follows up in sk-xr6.94: `launch.py fallback` doesn't yet handle a Claude Code build at its own usage limit.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, the merge-approval check, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:**
- Model choice for every new launch with no `--model`, through the factory fallback list. The Claude Code entries come after every Pi entry, so they're picked only when all Pi entries are limited.
- `factory/factory.yaml`: foreman reads it, so its coordinator gets the merge SHA.
- `~/.claude.json` gets one key per Claude Code build worktree. Running Claude Code sessions write this file too. If a concurrent write drops the key, the build shows as blocked at startup and the startup check reports it.
- Not in scope: a build with a report can't change harness (`restart` refuses it), so sk-xr6.91 needs a separate route.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
