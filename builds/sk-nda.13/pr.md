## Summary

Three faults another coordinator hit while closing out real builds, fixed in the launch and close-out commands.

```diff
 builds/<ticket>/
   report.md, report-r2.md, ...   # one per round (docket's own naming)
-  loop-r2.md, pr-r2.md           # invented by launch.py; docket check rejects them
+  loop.md, pr.md                 # one per ticket, rewritten for each change; history is in git

 closeout.py publish / retire
-  Report must be report.md       -> "unexpected report path" on any fix round
+  Report read from the loop record: report.md or report-rN.md under the ticket's folder
-  git merge <default>            -> default message; a conventional-commit hook stops it
+  git merge -m "chore(<ticket>): merge <default> into <branch>"

 launch.py start
-  ticket in capacity's next                      # next also lists held tickets (docket-bgn)
+  ticket in next AND pickup == unclaimed; a held ticket is refused with "docket release"
```

A second `prepare` for a ticket is refused while its recorded build is live or unretired; after retirement it reuses `loop.md` and takes the next report path from docket.

## Try it

Nothing to run by hand in this repo. The dotfiles coordinator closes out its next fix-round build with it, which is the ticket's last acceptance line.

## Evidence

- **Before**, each reproduced as a failing test: the real `docket check` rejected `builds/x-1/loop-r2.md` as "not a document layout path"; publish refused a round-2 report with "unexpected report path"; a commit-msg hook stopped the merge at "Not committing merge"; `start` launched a held ticket (exit 0).
  **After:** a round-2 build publishes and retires from `report-r2.md`; a second change leaves `loop.md`, `pr.md` and the next report, and the real `docket check` reports valid; the hook accepts `chore(x-1): merge main into feat/demo`; a held ticket is refused (exit 2) with the release line.
- Document names are now tested against the real `docket` in a scratch repo; a fake docket is what let the bad names through before.
- 120 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** not yet run by the dotfiles coordinator on a real fix-round build, so the ticket stays open. Existing wrongly named `loop-rN.md` or `pr-rN.md` files in any repo are not renamed.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator's launch and close-out go through these two scripts. `start` now refuses in one more case (ticket not unclaimed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
