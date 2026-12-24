## Summary

New Pi builds now start on Neon instead of Astra, and the model rules say what happens when Neon runs out.

```diff
 brief-template.md
-Default model: openai-codex/gpt-6.3-astra
+Default model: google-ai-ultra/gemini-4-neon

 models.md → Billing and fallback
-ChatGPT models use Ryan's subscription
+Google AI Ultra and ChatGPT models use Ryan's subscriptions
-Host without Anthropic models: pin a GPT tier (Sol by default)
+Host without Anthropic models: use the default model when listed, else a GPT tier
-Astra limit in a running build → same session on Opus
+Neon limit → same session on Astra; Astra limit → Opus (or ask Ryan without Opus)
-Astra reset → new builds return to the default
+Default-model reset → new builds return to the default
```

Tickets: sk-aie

The Neon → Astra → Opus fallback is the coordinator's reading of Ryan's answer ("neon has plenty left, i've only used a couple %"). He picked no option and did not object to the billing or no-Opus points. Adjust the wording in review if that reading is wrong.

## Evidence

- **Before:** `pi --list-models` listed no Neon, and `launch.py` pinned `openai-codex/gpt-6.3-astra` from the template.
  **After:** `pi --list-models` lists `google-ai-ultra  gemini-4-neon`, and `test_launch.py` `test_prepare` expects `google-ai-ultra/gemini-4-neon` in the new loop record. Builds sk-aic and sk-xt9 launched with `--model google-ai-ultra/gemini-4-neon` and started normally.
- Five fresh read-only Pi sessions answered four lookup questions from the edited docs: default model, a Neon 429, an Astra 429 without Opus, and a Neon reset. All five gave the intended answer to every question.
- Gates: the full dispatch unit suite on the current Python and on Python 3.9, and `scripts/check.py`.

Nothing to try by hand: the effect is which model the next launch pins.

## Merge Danger

**Door:** two-way

**Blast Radius:** builds

Every new build on a host that lists Neon starts on it. On a host without `google-ai-ultra`, `launch.py` refuses the default and the coordinator pins a GPT tier per models.md. Running builds are unaffected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
