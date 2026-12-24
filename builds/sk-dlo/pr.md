## Summary

Every new build in every project is named `<ticket id>-<slug>`, such as `sk-xr6.32-hc-contract` or `docket-xg4.29-footer`. The Herdr sidebar then tells you the project and ticket. This follows the owner's answer to sk-q-db44bdb71e7af25f. Builds already running keep their names.

```diff
 launch.py prepare / go --name <name>
-  any kebab-case name (free nicknames, hidden ids, no project; dotted ids refused)
+  <primary ticket id>-<lowercase kebab slug>; the id keeps its dot
+  refused before any worktree or slot ask, with the pattern and an example from the ticket
   name → default worktree folder · terminal name · herdr.space label
+  explicit --worktree <path> still reuses a differently named folder
   existing build records (restart, resume) keep their stored names
```

A bare id with no slug is refused. The slug tells apart different builds of the same ticket. Build tab titles and coordinator and chat names don't change. `launch.md` gives the rule with two examples.

Every project's coordinator meets the new rule at its next launch. A name that doesn't fit is refused with an example built from the ticket, so the fix is clear.

Tickets: sk-dlo

## Evidence

- **Before:** launching with `sk-xr6.32-hc-contract` failed with `expected a kebab-case build name`. A bad name with `go --self` got as far as the slot check before it was refused.
- **After:** five launch tests pass, using real git worktrees:
  - three valid names
  - `go` passes the dotted name unchanged to the terminal and the space label
  - an invalid name is refused early, with an example built from the ticket
  - an explicit worktree path is reused
  - an old-style build still restarts
- **Live Herdr probe:** both the terminal `name` and `labels.herdr.space` read `sk-dlo.1-name-probe`, so Herdr keeps the dot.
- **Test fixtures:** 11 closeout fixtures that used the old terminal names are updated, and all pass.
- **Gates:** all three pass at 819d87e:
  - `scripts/check.py`
  - the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** build launches

New launches in every repo refuse old-style names. Running builds and restarts are unaffected.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
