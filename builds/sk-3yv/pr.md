## Summary

When the coordinator does a build's work itself and the build terminal is gone, dispatch now tells it to record that with `docket doc takeover <ticket>`. docket then shows the ticket as the coordinator's build instead of `claimed, nothing running`.

```diff
 closeout.md
   Sent back
     checks failed       … If you fix it yourself instead, run the takeover first.
     conflicts with BASE … resolve a small one yourself (takeover first if the build terminal is gone)
+  Takeover: run `docket doc takeover <ticket>` once, before the first step, from the coordinator terminal.
+            Not for a live build, a build terminal or a --self build. Read a refusal; don't retry blindly.
 recovery.md
   Stopped without a report
+    … if you then finish its close-out yourself, run the takeover first.
```

docket writes the `- Taken over:` line, and dispatch scripts never write it. `launch.py` and `loop_record.py` have no takeover-like field.

Tickets: sk-3yv

## Evidence

Prose only, and nothing can be tried until a coordinator next takes over a build. `docket doc takeover --help` on the installed docket (docket#374, docket-f9v) matches the refusal conditions given in the prose.

- `python3 scripts/check.py`: 68 skills, 0 errors.
- Both dispatch unittest runs (current Python and 3.9): 672 tests, OK.

Not verified: a live `docket doc takeover` run. The next sent-back or stopped build that the coordinator finishes itself will be the first.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Coordinator instructions in every repo gain one command at the takeover points. A wrong run is refused by docket.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
