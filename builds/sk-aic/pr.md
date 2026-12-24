## Summary

`ask.py` no longer drops a new owner ask silently when the ticket already has a different open question or step.

```diff
 ask.py question|step <ticket> ...
   open records on the ticket?
-    any open question/step/PR → print "reused <id>", exit 0 (new ask not filed)
+    same kind + title + ask (or same step instruction) → "reused <id>", exit 0
+    open pull request → "reused <id> (new ask not filed; open pull request is the ask)", exit 0
+    different open question/step → exit 2:
+      "refused: <ticket> already has open question <id>; withdraw it with
+       `docket question withdraw <id>`, then file one ask that covers both"
```

Close-out and retire callers (`matches=`, `replace_owner=`) keep their behaviour and `Conflict` message. The Owner asks lines in `skills/tickets/SKILL.md` and `skills/dispatch/SKILL.md` now say a different open ask is refused and must be withdrawn and combined.

Tickets: sk-aic

## Evidence

- **Before:** on 2026-12-17 a second and third question on sk-aie, and a scope question on sk-stz, printed `reused` and filed nothing. Only the stop hook noticed.
  **After:** `test_ask.py` (15 tests): a different question, step, or cross-kind ask while one is open exits 2, names the open id and the withdraw command, and files nothing. The same ask (whitespace aside) prints `reused`, exit 0. An open pull request or pull hold prints `reused` with "new ask not filed".
- Five fresh read-only Pi sessions reading only the two edited skills all answered that a different question is refused, then withdraw and file one combined ask.
- Gates: the full dispatch suite on the current Python and on Python 3.9, and `scripts/check.py`.

Nothing to try by hand: the effect shows the next time a coordinator asks twice on one ticket.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Coordinators that relied on `reused` to swallow a second ask now get exit 2 and must combine asks. An owner hold is listed as a step, so the refusal suggests `docket step withdraw` where `docket release` is the usual way to end a hold. That is minor and left as is.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
