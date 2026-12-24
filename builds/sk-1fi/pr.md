## Summary

`closeout.py retire <ticket> --review` cleans up a research build while its results wait for your review. It removes the terminal, worktree and branch, and leaves the ticket and its review question alone. Docket closes the ticket when you Accept. Before this change, retire could only close a ticket (which docket refuses during review) or keep it with a new ask (a second ask beside the review).

```diff
 closeout.py retire
+  --review: requires an open review question on the ticket
+    removes terminal, worktree, branch; no close, no new question, no hold, no stage move
   --close, --keep      unchanged (--close still forwards docket's refusal)
 closeout.md step 8, Research results
+  send-back: fix round if the worktree is still there, else a fresh build
+  of the same ticket whose brief names the review question and says to read every comment
```

Tickets: sk-1fi

## Evidence

- **Before:** `retire --review` exited 2 with an unknown mode.
- **After:** four CLI tests pass, using real git worktrees and fake docket, Herdr and devserve:
  - cleanup leaves the ticket, notes and question unchanged
  - `--close` still forwards docket's refusal
  - an answered, unrelated or non-review question refuses, with nothing removed
  - the factory log is unchanged
- Removing either guard (question kind, no stage move) fails its test.
- Gates at e031caa: `scripts/check.py`, the verify-factory-stage-log check, and the dispatch suite on both Pythons, all pass.

The research build's stage log stays at its current stage. How it ends after Accept is your pick on sk-xr6.18.

**Overlaps PR 242 (sk-a8h)** in `closeout.md`'s Research results and step 8. Whichever merges second keeps this PR's text for those two hunks, and sk-a8h's changes everywhere else.

## Merge Danger

**Door:** two-way

**Blast Radius:** retire

A new opt-in mode. Existing modes are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
