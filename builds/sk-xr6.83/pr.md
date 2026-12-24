## Summary

A fix round for a failed check now tells the build to rerun just the failing test before running the full gate. In docket (docket-nwi.51), the single test went red and green in 2.5 s, against about 10 minutes plus a gate-slot wait for a full gate.

```diff
 closeout.md  Sent back → checks failed
-  read the failing logs; send the findings as a fix round
+  name the failing test and the repo's command to run it alone in "## This round"
+  the build runs it first, fixes and reruns until it passes, then the full recorded gate
+  examples: docket's cargo test … -- --exact, python3 -m unittest <module>.<Case>.<method>
```

Tickets: sk-xr6.83

## Evidence

- Docs only. `scripts/check.py` and the dispatch suite pass at b7d204c.
- Raised by the docket coordinator from docket-nwi.51's measurement.

## Merge Danger

**Door:** two-way

**Blast Radius:** fix-round briefs for failed checks

🤖 Generated with [Claude Code](https://claude.com/claude-code)
