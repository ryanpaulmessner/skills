## Summary

`launch.py fallback` now actually switches a limited Pi build's model. A coordinator's `hc send` wraps text as `<hc from=…>…</hc>`, so `/model …` reached Pi as a prompt, which went to the limited model and earned a second 429. Pi slash commands are now typed unwrapped with `hc keys`. Prompts stay on `hc send`.

```diff
 send_to_build(address, message)
   agy  → Escape quota menu, confirm empty editor, hc send   (sk-0dz)
-  Pi   → hc send
+  Pi, message starts with "/" → type_slash:
+         hc read; refuse unless two adjacent ──── rules (empty editor)
+         hc keys -- <one key per char, space, shift+x> esc enter
+  Pi, prompt → hc send
```

`models.md`'s recipe for switching a model by hand uses the same method.

Tickets: sk-0l2

## Evidence

Nothing to try by hand until the next Pi usage limit.

- **Before:**
  - On 2026-12-18 the dotfiles coordinator's `fallback dot-vu4` printed "unconfirmed model switch to openai-codex/gpt-6.3-astra", because `/model` arrived wrapped.
  - The fallback tests fail the same way when `/model` goes through `hc send`: "unconfirmed model switch to anthropic/claude-opus-5-5".

  **After:**
  - The fallback tests assert `/model` and `/bifrost pin` go through `hc keys` and only the continuation goes through `hc send`.
  - New tests:
    - refusals for a draft in the editor, including one that appears before the second command;
    - unsupported characters;
    - a screen with no editor rules, where nothing is typed;
    - uppercase encoding.
- Live scratch Pi sessions (t2rt, t2sm, both stopped):
  - `hc keys` accepts single characters only. `space` and `shift+<letter>` work. `esc` then `enter` dismisses the `/model` autocomplete and submits.
  - `type_slash` switched an idle Pi from gemini-4-neon to gemini-4-carbon.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python (566 OK) and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Pi slash commands sent through `send_to_build` refuse when the editor can't be confirmed empty. Prompts are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
