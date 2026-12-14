## Summary

`coordinator-start` run from a shell inside a Herdr space titled like the repo now puts the coordinator in that space, as a new tab, instead of making a second space with the same title.

```diff
 coordinator-start [--focus] [repo]
   already running (role=coordinator, cwd = main checkout) -> reuse, unchanged
-  start with herdr.space=<repo name>            # always its own label space
+  caller's terminal is in a space whose title == repo name
+      -> start with herdr.space=<that space's id>   # joins it; Herdr adds a tab
+  otherwise (other title, or run outside Herdr)
+      -> start with herdr.space=<repo name>         # as before
```

Cause: a hand-made space has an id that differs from its title, and the launcher always used the repo name as the id.

## Try it

In a hand-made Herdr space titled exactly like a repo that has no live coordinator, from a shell in that repo:

```sh
~/dev/utils/skills-joinspace/skills/dispatch/scripts/coordinator-start --focus .
```

You should see the coordinator open in a new tab beside your shell, and one space with that title in the space list. After merge the installed `coordinator-start` does the same.

## Evidence

- **Before:** the owner's run in a hand-made `dotfiles` space left two spaces titled dotfiles, one holding his shell and one holding the coordinator, which then looked "gone from my tab". The new test failed with `herdr.space=demo` where the caller's space id `sp3` was expected.
  **After:** 9 of 9 launcher tests pass, including duplicate titles (the caller's own space is chosen), a differently titled caller and no caller.
- Probe and real run in a scratch space the build made and removed, with `sleep` in place of the coordinator command: `herdr-app ls` went from one tab holding the shell to the same space with a second tab holding the new terminal; no second space.
- 113 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** no real coordinator session was started by the build; the owner's repeat of his steps is the last acceptance line and the ticket stays open for it. The layout is read once: a space renamed between the read and the start is not handled.

## Merge Danger

**Door:** two-way

**Blast Radius:** launcher

🤖 Generated with [Claude Code](https://claude.com/claude-code)
