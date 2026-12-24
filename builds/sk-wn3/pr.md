## Summary

Every structure or navigation option a design pack puts to the owner now has its own rough mockup. That follows the owner's correction of 2026-12-20, because words-only structure questions get misread. Step 4 is rewritten, not appended to.

```diff
 design-pack step 4 (UI part)
-  New pages, a new navigation section, or renamed areas: ask the user in chat to run
-  /information-architecture before the mockups.
+  Map the affected hierarchy and labels yourself, then build a separate rough mockup for
+  every structure or navigation option, showing the structural difference.
+  When presenting, put each option's mockup beside its label; ask for the pick only once
+  every option is pictured.
 flow
-  Sitemap, navigation, labels → information-architecture*
+  Standalone sitemap, navigation, or labels → information-architecture*
```

Docket records the same rule with its own check in docket-fbu.

Tickets: sk-wn3

## Evidence

The drill used five fresh read-only Pi sessions per round. Each got the same spec, which adds a page and a new Shipping navigation section.
- **Before:** 5 of 5 handed the structure question to the owner in words, asking them to run `/information-architecture`. 0 of 5 asked for a pictured choice.
- **After:** 5 of 5 planned one rough mockup per option and pictured both options in the first decision message. 0 of 5 planned a words-only question.

This drill checked plans only, with no live owner exchange and no mockups rendered. The redacted prompts, responses and scoring are in `builds/sk-wn3/evidence/drill.md` in the coordinator's checkout.

Gate: `scripts/check.py` passes, with the always-on cost unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** design packs

This changes two lines of skill text.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
