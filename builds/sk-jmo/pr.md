## Summary

Two small text fixes found while working today, in one pull request (sk-jmo and sk-euh).

```diff
 sk-jmo — skills/dispatch/brief-template.md, Standing rules
   Start no child agents unless this brief explicitly authorizes them.
+  Authorized without asking: the fresh test sessions this brief requires, as read-only
+  interactive pi, labelled scratch=1 and ticket=<id>, at most five at a time.
+  No other child sessions.
 skills/dispatch/launch.md, Skills bullet
+  Fresh test sessions a brief requires are already authorized by its Standing rules;
+  authorize any other child session here in words.

 sk-euh — skills/to-tickets/references/files.md
+  In a docket repo every body, the epic's included, starts with the approval parts from the
+  tickets skill; the spec or What to build / Interfaces / Acceptance go under ## Details.
 skills/triage/SKILL.md, apply the outcome
+  (in a docket repo also keep its approval parts, per the tickets skill)
```

## Evidence

- **Before (sk-jmo):** two builds today (sk-mt0, sk-edu) stopped to ask whether they may start the fresh test sessions their own brief required; each cost a coordinator turn.
  **After:** the authorization and its limits are in every brief's Standing rules.
- **Before (sk-euh):** the to-tickets reference showed a raw spec as the ticket body, which docket's new check refuses.
  **After:** it says where the approval parts and the spec go.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 224 tests OK; `python3 scripts/check.py` → 0 errors.

**Not verified:** no fresh-session test of either wording. The first real evidence for sk-jmo is the next build whose brief requires test sessions; if it still asks, the wording failed.

## Merge Danger

**Door:** two-way

**Blast Radius:** briefs

Every new brief carries a standing authorization for read-only test sessions. It is limited to read-only pi sessions with the scratch label; any other child session still needs words in the brief.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
