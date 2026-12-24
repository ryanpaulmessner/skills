## Summary

A design round's ticket always has an open design question before its build is removed. Retire now refuses a design round when any ticket lacks one, and `closeout.md` files the questions first. On docket-xg4.35, retiring first left the ticket Go with no build and no question, so docket gave it a second design slot.

```text
closeout.md step 3
  check mockups → file a pictured design question per ticket → retire
closeout.py retire --design-round
  verify pr-assets pins + an open design question per ticket → remove the build
  missing question → refuse before teardown, naming the ticket and the filing command
  --discard-design-branch → no pins or questions needed (abandon), as today
```

Tickets: sk-xr6.20

## Evidence

- **Before:** with valid image pins and no design question, retire removed the prototype build (`AssertionError: 0 != 2`).
- **After:** it refuses, and the worktree, branch, terminals and loop are kept. All 13 round tests pass. They cover:
  - missing, answered and non-design questions
  - a batch with one ticket missing its question
  - every ticket with an open question: retires
  - discard with no questions: retires
- Gates at 0a514c5: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons, all pass.

If docket can't be read, retire now refuses rather than going ahead without proof.

## Merge Danger

**Door:** two-way

**Blast Radius:** design-round retire

Only a design round that skipped its question is refused.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
