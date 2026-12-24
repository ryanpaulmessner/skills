## Summary

A build's read-only Pi test sessions now start on the build's own model instead of Pi's global default.

```diff
 brief-template.md → Standing rules
-  read-only interactive pi (`hc run --bg`, `--tools read --no-mcp …`)
+  read-only interactive pi (`hc run --bg`, `pi --model {model} --tools read --no-mcp …`)

 launch.py
   prepare:        template.format(…, model=<resolved launch model>)
   prepare_round:  template.format(…, model=fields['Model'])   # latest model after any switch
```

Tickets: sk-e6j

## Evidence

- **Before:** on 2026-12-17 the sk-aic and sk-xt9 builds each started five lookup sessions with no `--model`. They opened on Codex, hit its usage limit and had to be rerun on Neon.
  **After:** `test_prepare` checks the launch model appears in the test-session command and no literal `{model}` is left. `test_brief_pins_model_on_test_sessions` checks an explicit `--model` in prepare, and that a fix round uses the switched model from `loop.md`, not the launch model.
- Five fresh read-only Pi sessions given a rendered brief all produced `hc run --bg … -- pi --model acme-ai/test-model-9 --tools read …` exactly.
- Gates: the full dispatch suite on the current Python and on Python 3.9, and `scripts/check.py`.

Nothing to try by hand: the next build that runs a lookup check starts its test sessions on its own model.

## Merge Danger

**Door:** two-way

**Blast Radius:** briefs

Only new briefs change; running builds keep the brief they were given. `prepare` and `prepare_round` are the only callers that format the template.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
