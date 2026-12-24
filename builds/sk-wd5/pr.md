## Summary

`scripts/check.py`'s always-on budget now measures the skill list the way Pi renders it, so the number reflects what every session actually pays. The limit is converted at the same ratio, so the gate is no looser and passes today.

```diff
 always_on_cost(skill)
-  (len(name) + len(description)) // 4
+  len(<skill><name>…</name><description>…</description><location>$HOME/.agents/skills/<name>/SKILL.md</location></skill>) // 4
 check
+  list skills in ~/.agents/skills and ~/.pi/agent/skills that aren't house skills, as information only
 catalog.toml
-  always_on_tokens = 2500
+  always_on_tokens = 4200        # 2500 × 4109 / 2469, rounded up to the next 100
```

Tickets: sk-wd5

## Evidence

- **Before:** `68 skills, always-on ~2469/2500 tokens, 0 errors`. Research sk-52z.3 measured Pi's real list at 16,480 characters, about 1.67 times that.
  **After:** `68 skills, always-on 16438 chars = ~4109/4200 tokens (old measure 2469), 0 errors`, within 0.25% of the measurement. Outside skills (Omarchy, superwhisper) are listed once each by real path, information only.
- `RenderedBudgetTest`: block shape and XML escaping, fake-home location, house total within 3% of 16,480, outside list, dedupe by real path, folders absent. Tests run with a fake `HOME`, and no user path is committed.
- `python3 -m unittest discover -s scripts`: 29 OK on the current Python and on 3.9.

No Try it beyond running `python3 scripts/check.py`, which prints the new line.

## Merge Danger

**Door:** two-way

**Blast Radius:** skills gate

Every skills commit runs this check. The house total depends a little on the home path's length, so a machine with a shorter home reads a few tokens lower. The 3% test fails on a large description edit by design.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
