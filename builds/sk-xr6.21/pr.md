## Summary

After you accept a research build's results, its stage log ends on the factory graph, review → close-out → end, as you picked (option A on sk-xr6.18). It extends sk-1fi's `retire --review` (PR 263, merged).

```diff
 factory.yaml
+  edge review → close-out, research tickets only (x-house condition)
 check_factory.py
+  refuses a missing or malformed research condition
 loop_record.py
+  a code ticket taking review → close-out is logged off-graph
 closeout.py retire <id> --review
   review still open      → clean up; the log stays at review
+  Accept verified, ticket closed → log review → close-out → end (cleanup already done or not)
+  repeated               → no second end
```

Tickets: sk-xr6.21

## Evidence

- **Before:** with a fake docket and real git, four cases failed:
  - retiring after Accept refused the answered review
  - retiring after early cleanup looked for a PR that doesn't exist
  - a code ticket's review → close-out logged as `allowed`
  - malformed conditions weren't rejected
- **After:** those CLI tests pass. A repeated Accept retirement leaves the log byte for byte unchanged.
- **Model:** the stage-log model checks 909 states with no faults and 3,404 with one fault, and finds no violations. All 24 mutants are caught, including a missing research edge and an Accept row that skips close-out.
- **Gates:** all seven pass at the merged head:
  - `scripts/check.py`
  - the stage-log check and mutants
  - the dispatch and `scripts` suites on both Pythons

Follow-up filed as sk-xr6.26: research sent back after early cleanup needs a fresh prepare, and nothing on the factory graph leads there from review.

## Merge Danger

**Door:** two-way

**Blast Radius:** stage log

Only closed research tickets with a current Accept take the new edge.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
