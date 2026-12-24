## Summary

After the owner picks a new design and the coordinator records it with `launch.py design`, the next `launch.py round` uses that pick. Before, it copied the old pick from the previous brief and docket's approval check refused the round.

```diff
 round --from <findings>
-  brief-rN ## Design = previous brief's ## Design
+  brief-rN ## Design = loop.md's Design lines      # what `design` records
+  findings with a different ## Design → refused before anything is written
```

The first brief still takes Design from its fills. Records with no Design line keep the old behaviour.

Tickets: sk-vpo

## Evidence

- **Before:** launch with a pick, record a new pick, then `round --from` → exit 2, `no matching current approval on demo-q-1; … round rolled back`.
  **After:** `test_round_renders_the_recorded_pick`: the round succeeds, `brief-r2.md` carries the new pick, and the loop has only the new Design line.
- `test_round_refuses_fills_that_disagree_with_the_recorded_pick`: a stale Design in the findings is refused, and the loop and brief are untouched.
- Dispatch suites: 718 OK on the current Python and on 3.9.

No Try it: the next design round uses it.

## Merge Danger

**Door:** two-way

**Blast Radius:** design rounds

Only rounds with a recorded pick change. Approval checks are untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
