## Summary

Builds stop spending their first turn asking whether the base moved. They have no GitHub access, so they can't fetch to check, and the coordinator already says when it moves.

```diff
 factory/workers/builder/worker.md
+  Start on the brief's base and cached origin refs, which are current at launch. Builds can't fetch
+  and don't ask whether the tip moved; the coordinator sends "tip moved" or a merge round when the base changes.
 skills/dispatch/launch.md
+  If the base changes after launch, send the build "tip moved" or a merge round; the build cannot fetch to check.
```

Tickets: sk-xr6.25

## Evidence

- **Drill:** fresh Sol sessions were given the builder rules and a sample brief, and the drill counted first-turn asks to confirm the base. Asks fell from 1/3 before the change to 0/3 after. All three patched sessions did the task on their first turn. The drill doesn't measure the rate on live builds.
- A probe of the production `worker_body()` showed the rule appears exactly once in the launched prompt.
- **Gates:** both pass:
  - `scripts/check.py`
  - the dispatch suite

## Merge Danger

**Door:** two-way

**Blast Radius:** build prompts

One line in every build's rules.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
