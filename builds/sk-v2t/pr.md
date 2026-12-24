## Summary

When Anthropic credits run out, builds go on with ChatGPT, using the cheapest tier that won't cost more rounds. That's the owner's instruction from 2026-12-19.

```diff
 limit evidence
+  "credit balance is too low" (Pi wraps it across lines)  → every anthropic/* model limited, until: null
 factory.yaml x-house.models
-  fallback: haiku, sonnet, gpt-6.3-astra, opus
+  fallback: haiku, sonnet, opus, gpt-6.2-sol
+  complexSlice.fallback: gpt-6.3-astra
+  stepUp: gpt-6.2-sol → gpt-6.3-astra at fix round 2
 launch.py
+  --complex builds fall back to Astra first
+  a Sol build's second fix round runs on Astra (live /model switch, or relaunch if stopped)
```

Luna stays a coordinator choice for chores, and Terra is left out. `reset-limit` on any one Anthropic model clears every credit mark.

Tickets: sk-v2t

## Evidence

- The credit error's on-screen form comes from the installed pi-coding-agent source: `Error: 400 {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low …"}}`. No credits were spent.
- **Before:** that screen wasn't limit evidence, and the first GPT fallback was Astra.
  **After:** a captured credit screen, wrapped at 96 columns, marks haiku, sonnet and opus limited. The next build gets gpt-6.2-sol, and a `--complex` build gets gpt-6.3-astra.
- A live Sol build's second fix round types `/model openai-codex/gpt-6.3-astra` before sending. Its first round stays on Sol. While Astra is limited, the round stays on Sol and warns.
- The new tests failed against the old code (9 of 9 behaviour tests) and pass now. Dispatch suites: OK on the current Python and on 3.9. `verify-factory-stage-log` and `check_factory.py` pass.
- `launch.py model show`:
  ```
  Fallback: anthropic/claude-haiku-5-5, anthropic/claude-sonnet-5-5, anthropic/claude-opus-5-5, openai-codex/gpt-6.2-sol
  Complex: anthropic/claude-opus-5-5, fallback openai-codex/gpt-6.3-astra
  Step-up: openai-codex/gpt-6.2-sol -> openai-codex/gpt-6.3-astra at fix round 2
  ```

Try it: run `python3 ~/dev/utils/skills/skills/dispatch/scripts/launch.py model show` after merge. You should see the four lines above.

## Merge Danger

**Door:** two-way

**Blast Radius:** model choice

Once this merges, the model choice changes for every build. A `--complex` build that hits any limit on Opus, including a plain rate limit, now goes to Astra instead of wrapping around to Haiku. Opus comes before Sol in the general list now that Astra has left it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
