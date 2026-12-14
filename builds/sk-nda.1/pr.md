## Summary

The skill that explains the ticket tool is now called `tickets` and leads with docket. Foreman survives only as the offline fallback for repos that have `tickets/` but no `docket.toml`.

```diff
 skills/
-  foreman/SKILL.md      # "Use for offline repo tickets, document paths, or user-approved foreman adoption."
+  tickets/SKILL.md      # "Use for repo tickets, document paths, docket questions, go marks, capacity or stages."
+    docket.toml present  -> TICKETS=docket; docket --skill for questions, go marks, capacity
+    only tickets/        -> fallback: TICKETS=foreman, offline verbs only, never its services
+    neither              -> untracked: stop and ask before onboarding
   17 other skills, catalog.toml, README.md, AGENTS.md   # refer to `tickets`
```

Kept on purpose: the `FOREMAN_SESSION` variable (its rename is sk-nda.3), the real `foreman` executable and config names in the fallback scripts and their tests, provenance comments, and the BEGIN/END FOREMAN markers in AGENTS.md (a tool may rewrite that block). Also carries the coordinator's pending ticket closes and question records.

## Evidence

- **Before:** 18 skills mentioned foreman, most as "select $TICKETS per the foreman skill"; the skill sent every question to chat.
  **After:** `rg -il foreman skills` lists 14 files, each one of the kept cases above; no skill text sends an agent to a foreman board, card or service.
- Two fresh sessions given only the new skill file: in a folder with `docket.toml` and `tickets/` the answer was `docket ready` with questions raised through `docket question new`; in a folder with only `tickets/` it was `foreman ready` with questions to the owner in chat.
- Link change proven in a scratch home: exactly two `tickets` links added and two `foreman` links pruned.
- Coordinator on the merged branch: `python3 scripts/check.py`: 68 skills, ~2470/2500 tokens, 0 errors; dispatch and devserve unit tests pass. One merge conflict with main in `skills/flow/SKILL.md` was resolved by keeping both changes.

**Not verified:** the live links are not changed by this pull request: until the coordinator runs `scripts/link.py --apply` after merge, sessions load the skill under its old name, and after it, a session started earlier may still hold the old name. Five AGENTS.md files in other repos still name the old skill (listed in the build report) and belong to their owners.

## Merge Danger

**Door:** two-way

A rename is easy to revert in the repo; the live links must then be re-applied.

**Blast Radius:** every session

Every agent session loads these skills from this checkout. Between merge and the link step, any text that says "the `tickets` skill" points at a link that does not exist yet.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
