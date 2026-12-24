## Summary

house-guard now reads `mv`'s options the way GNU `mv` does, so a Pi build can't move docket's owner-record store away by putting the destination first.

```diff
 removed(args)
   if mv
-    sources = every argument except the last
+    operands, target = mv_operands(args)   # -t DIR, -tDIR, -vt DIR, --target-directory[=]DIR,
+                                           # -T / --no-target-directory, -S/--suffix values, --
+    sources = every operand if target else every operand except the last
```

Before, `mv -t /tmp/x "$XDG_DATA_HOME/docket"` passed: the store was the last argument, so it was treated as the destination and never checked.

Tickets: sk-fs1

## Evidence

- **Before:** with the 13 new cases in `pi/house-guard/test.ts`, `node pi/house-guard/test.ts` gives 9 FAIL on the old code, including the three cases in the ticket (`mv -t /tmp/x "$DOCKET"`, `mv --target-directory=/tmp/x "$DOCKET"`, `mv -t/tmp/x "$DOCKET"`).
  **After:** 419 ok, `all ok` (baseline 406).
- Blocked now, with the owner-record refusal: the three above, plus `--target-directory DIR`, `-vt DIR`, `-t DIR -- "$DOCKET"`, `"$DOCKET" -t DIR`, `-T "$DOCKET" /tmp/x` and `-- "$DOCKET" /tmp/x`.
- Still allowed: `mv -T /tmp/x "$DOCKET"` (the store is the destination), and moving one file out of the store's folder with `-t` or `-T`.
- `python3 scripts/check.py`: 0 errors.

No Try it: nothing a user runs changes; the tests are the proof.

Not in this PR: dotfiles' Claude Code hook `docket-owner.py` over-blocks the allowed `mv -t`/`-T` forms (a false positive, not a bypass). Routed to the dotfiles coordinator.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Only the house-guard's `mv` check changes. A parse it can't follow falls through to the existing fail-closed "Could not verify" block.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
