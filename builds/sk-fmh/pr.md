## Summary

When Pi's guard refuses a write because git didn't answer in time, its message now says so, using docket-owner's own text. Before, it showed the generic "ask the owner" text. Writes are still refused.

```diff
 pi/house-guard/check-file.py
   except ValueError
+    QueryFailure (incl. GitTimeout, from the docket-owner hook already loaded) → print the hook's message, refuse
     anything else → generic owner refusal, refuse (unchanged)
```

Tickets: sk-fmh

## Evidence

- **Before:** the new Pi `write` test got `Docket: ask the owner through a docket question.` instead of the git message.
- **After:** `node pi/house-guard/test.ts` prints `all ok`. Through the Pi tool handler, the tests cover:
  - `GitTimeout` and `QueryFailure`: refused, showing the hook's message
  - an ordinary refusal: the same text as before
  - an older hook with no `QueryFailure`: still refused
- Gates at e98f094: `scripts/check.py` and `node pi/house-guard/test.ts` pass.

No Try it: it needs git to stall for 2 seconds.

## Merge Danger

**Door:** two-way

**Blast Radius:** Pi refusal text

Only the message changes. Every write that was refused is still refused.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
