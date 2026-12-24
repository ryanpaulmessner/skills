## Summary

After the owner picks a design, a design round that was never retired no longer blocks the build. `retire --design-round` now accepts an answered question as well as an open one. When `go` meets a leftover prototype on an after-pick grant, it refuses and names the exact retire command. The coordinator then runs that retire command and rerun `go`. No more hand cleanup and renaming of branches.

```diff
 closeout.py retire <t> --design-round
-  needs an open design question            → "missing open design question" after a pick
+  open or answered design question
   refuses a dirty worktree or a live prototype terminal   (unchanged)
+  keeps the prototype branch as archive/<branch> (numbered if taken; never overwrites, never deletes)
 launch.py go <t> on an after_pick grant, prototype worktree still present
-  "inspect existing build"
+  names the exact `closeout.py retire <t> --design-round` command; after it, go launches from base
```

The build chose an explicit retire over having `go` retire the round itself, so a launch never cleans anything up as a side effect. Retire runs its own checks, and you see its exact refusal if cleanup isn't safe. `closeout.md` and `launch.md` give the two commands. Docket's question model and the factory graph don't change.

This fixes the stuck state behind docket-5de and the six other docket rounds in the same state.

Tickets: sk-xr6.33

## Evidence

- **Before:** the answered-round fixture was refused with `missing open design question`. The after-pick `go` test got `inspect existing build`.
- **After:** eight CLI tests (real git, fake docket and Herdr) pass. They run `go`, get the retire command, run `retire`, then `go` again, ending with a running build from a clean base. The original prototype commit is still there under `archive/`. They also cover:
  - archive name collisions
  - refusing a dirty or live prototype
  - the pre-pick route
- **Scratch docket probe:** after the pick, the question's state changes from `open` to `answered`. `slot ask … after_pick` returns `granted`.
- **Gates:** all five pass at f3ea8ce:
  - `scripts/check.py`
  - the stage-log check and its mutants
  - the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** design rounds

Prototype branches are renamed, never deleted, so their work is always recoverable.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
