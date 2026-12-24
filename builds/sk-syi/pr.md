## Summary

`models.md` now allows Haiku 5.5 and Sonnet 5.5 as Pi builders, on Ryan's decision of 2026-12-18.

```diff
-Opus 5.5 in Pi bills as API usage. … Never Sonnet or Haiku in Pi.
+Anthropic models in Pi bill as API usage. … Haiku 5.5 (`anthropic/claude-haiku-5-5`) and Sonnet 5.5
+(`anthropic/claude-sonnet-5-5`) are allowed Pi builders and bill as API usage; Haiku 5.5 is the current
+default (Ryan, 2026-12-18).
```

The complex-slice Opus rule and the stuck-review Fable rule don't change.

Tickets: sk-syi

## Evidence

Nothing to try by hand: one sentence of rules.

- **Before:** `models.md` forbade Sonnet and Haiku in Pi. On 2026-12-18, after the Antigravity quota ran out, Ryan moved builds to "pi w/ a lower priced anthropic model" (Sonnet 5.5), then to "pi/haiku 5.5, change the rules if necessary" (relayed by docket-chat). This desktop's default is `anthropic/claude-haiku-5-5`.
  **After:** the rule names both models as allowed, with Ryan's decision and its date.
- Gate: `python3 scripts/check.py`: 0 errors, always-on budget unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Rule text only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
