## Summary

Ticket and record changes only; no skill text or script changes.

```diff
 tickets/
-  sk-0ec  move foreman rules into the foreman skill   # closed: rules retired with the factory
-  sk-os0  spec interview questions in one card        # closed: foreman board cards are gone
-  sk-bmf  dispatch go queue                           # closed: merged in #18
-  sk-j48  approval placeholder for #18                # closed
-  sk-ol2  lesson: unseen go mark                      # closed: check merged in #19
-  sk-9ro.4  Postgres role for previews                # filed and closed today
+  sk-9ro.5  register GW2 and We Go Next with devserve # building
+  sk-9ro.6  tmux backend fails its real-service tests # building
+  sk-bw6  house-guard tests for the branch ticket-id rule
+  sk-d3m  one command starts a repo's coordinator
+  sk-hvo  trim go-state.py once docket reports stale claims
   sk-9ro.3  status reset to open; now blocked on sk-9ro.5
 questions/   four owner answers from today
 builds/      reports for sk-7on and sk-qvy; briefs and loop records for sk-9ro.5 and sk-9ro.6
 reports/     pstack review for sk-l6u
```

The two running builds need this on main: their worktrees lack the ticket files for sk-9ro.5 and sk-9ro.6, which made the commit hook's `docket check` refuse them.

## Evidence

- **Before:** `docket check` in a build worktree: `{"valid":false,"errors":[{"file":".git/docket/go/sk-9ro.5","reason":"unknown go ticket in this checkout"}, ...]}`
  **After:** on this branch, `docket check`: `{"valid":true,"errors":[]}`; `python3 scripts/check.py`: 68 skills, ~2468/2500 tokens, 0 errors.
- sk-9ro.4's close is backed by a verified role (createdb, query, dropdb), the merged dotfiles setup task, and a recorded integration run (14 pass, 29 tmux failures filed as sk-9ro.6).

**Not verified:** sk-clh and sk-3iq are left open on purpose, pending the owner's decision.

## Merge Danger

**Door:** two-way

A closed ticket can be reopened with `docket reopen`.

**Blast Radius:** board

The docket window shows six tickets closed and five new ones.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
