## Summary

A build's fixed rules now live in the builder worker file, and the brief carries only this build's task. Each build's prompt starts with the worker body and then says to read the brief, so the rules are sent once instead of being copied into every brief.

```diff
 factory/workers/builder/worker.md
+  standing rules, ticket rule, required skills, previews, build loop, report format
 skills/dispatch/brief-template.md
-  Standing rules, Build loop, Report back, …
   Goal, Read first, Skills, Decisions, Scope, Browser checks, Design, Done when, Tickets
+  ## This build: ticket, coordinator, worktree and branch, main checkout, base, report path
 launch.py start
-  prompt = "Read <brief> and do what it says."
+  prompt = <worker body> + "\n\nRead <brief> and do what it says."
```

Fix rounds go through `start`, so their prompts also begin with the worker body.

Tickets: sk-oc9

## Evidence

- `test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules`: the prompt starts with the worker body, and each rule appears once there and not in the brief. The brief has no Standing rules, Build loop or Report back.
- No rule was dropped. A script check finds every old template line exactly once in the worker body or the template. The reworded lines are listed in the build report: per-build values became placeholders that point at `## This build`.
- A multi-line `hc send` arrived as one submission in a scratch terminal. The first live fix round on a real Pi build is the one place to watch.
- Dispatch suites: 717 OK on the current Python and on 3.9. `verify-factory-stage-log`: no rule breaks.

No Try it: the next launch uses it.

## Merge Danger

**Door:** two-way

**Blast Radius:** every build

Every build's prompt changes. If a build misses a rule, revert this PR and the old template comes back.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
