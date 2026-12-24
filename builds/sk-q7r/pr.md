## Summary

Agents filing a bug about how something looks now attach the pictures to the ticket with docket's `--picture`, in viewing order. Before, they mentioned a file path in prose that you couldn't open from the ticket. Docket added the flag in docket-1ph.12 (docket PR 552).

```diff
 skills/tickets/SKILL.md, Docket approval parts
+  visual bug: set Visual change; `docket new --picture REF` (repeat, viewing order);
+  later: `docket attach ID --picture REF`; local evidence git-ignored, never uploaded;
+  pr-assets: same-project URL pinned to a full commit
+  body replacement keeps `## Pictures`
 skills/to-tickets/SKILL.md
+  visual bugs: one link to that rule
```

Tickets: sk-q7r

## Evidence

- **Names checked:** the builder checked the flags, the `attach` command and the `## Pictures` heading against docket at `48cbad8`. The installed docket predates it; `docket attach` is unknown there until docket's next install.
- **Gates:** `scripts/check.py` (description budget unchanged) and the stage-log check pass. The first gate run failed when TLC hit "Disk quota exceeded" in `/tmp`, which other repos' scratch had filled; the rerun with `TMPDIR=/var/tmp` on the same head passed.

## Merge Danger

**Door:** two-way

**Blast Radius:** wording in two skills

Docs only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
