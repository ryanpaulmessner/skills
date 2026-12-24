## Summary

New builds get their worktree in one folder beside the repo, `<checkout>-worktrees/<build name>`, instead of as another sibling of the repo. A new `worktree_sweep.py` lists which worktrees it would remove, move or keep, with a reason for each, and changes nothing unless asked. On 2026-12-19 docket had 85 worktrees beside it, dotfiles 24, form-engine 15 and skills 7; retire only cleans up on the happy path, so the rest stay forever.

```diff
 launch.py prepare
-  worktree at <checkout parent>/<build name>
+  worktree at <checkout>-worktrees/<build name>    (code checkout when linked)
   resume, restart, rounds, repin: use the path in loop.md, so existing builds keep working
+worktree_sweep.py <main checkout>         dry run: would remove / would move / kept, with why
+  --apply            remove merged, clean, idle worktrees not named by an open loop record
+  --apply --move     also move clean, idle, published, unmerged legacy siblings not named by any loop record
 closeout.py retire  (its own target only)
+  also refuses while another live terminal works in the tree, or the registration is locked
```

- **Retire keeps today's rules otherwise.** It still removes dispatch's own runtime files (`.pi` included) and local merges of the base, so a merged build is cleaned up at close-out.
- **The sweep is strict.** It keeps any worktree with uncommitted changes, untracked or ignored files, commits on no remote branch, a live terminal, a lock, or an open loop record.
- **Not included:** moving the 90 legacy worktrees that loop records still name (skills 19, docket 71). Those need their records and session paths changed too, so they get a separate ticket. Running the sweep at coordinator start is also left out.

## Evidence

Try it, read-only: `python3 skills/dispatch/scripts/worktree_sweep.py ~/dev/utils/skills` from the main checkout. Expected: one line per worktree with `kept`, `would remove` or `would move` and a reason, and nothing changed on disk.

- Dry run on this machine (2026-12-21): 8 removals and 1 move proposed, 132 kept. The two builds still waiting for a slot are kept as `named by an open loop record`.
- **Before** (review round 2): the same dry run listed four prepared builds as `would remove … merged into the remote base`.

  **After:** they are kept. A CLI test with real Git covers a prepared build at its base commit kept in preview and apply (absolute and `~/` paths), a damaged log still keeping the tree, and removal once its log reaches `end`.

- Sweep tests use real throwaway Git repos for each keep rule: changes, untracked and ignored files, unpushed commits, a live terminal's working directory inside the tree, locked and detached worktrees, and the main checkout.
- The four existing retire tests are unchanged and pass.

Not verified: a real `--apply` or `--move`. Run a fresh dry run first, with coordinators idle.

## Merge Danger

**Door:** two-way for the layout, one-way for anything `--apply` removes

**Blast Radius:** every repo dispatch launches builds in

New builds land in a new folder; existing builds keep their recorded paths. The sweep removes nothing unless run with `--apply`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
