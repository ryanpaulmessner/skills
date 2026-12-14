## Summary

The dispatch skill now says what docket's "sent back" line means: get the work fixed and pushed. It is never an approval or a request to merge.

```diff
 dispatch SKILL.md, Wake-ups table
+| [docket] <repo> #<n> sent back: <reason> at <sha> | Follow "Sent back" in closeout.md |

 closeout.md
+## Sent back
+  docket pull sent-back <url> --json; the record's head must be the branch's current head,
+    otherwise say it is missing or stale and stop
+  checks failed       -> read the failing checks, send them to the original build as a fix round
+                         (terminal gone: recovery.md, or a coordinator change)
+  conflicts with BASE -> merge the base into the branch; small conflict resolved here, large one sent back
+  then close-out again, gates, closeout.py publish
+  not an approval, not a request to merge, never a question; an approval on record stays,
+    and the merge waits for the push and passing checks on the new head
```

The "ready" and "merged" rows were shortened to make room (the file is 9,788 of 9,800 bytes); they keep the same instructions.

## Evidence

- **Before:** five fresh sessions given the line twice (failed checks with a live build; a conflict on an approved pull request): 4 of 5 read the record first, none as JSON, one started from `gh pr view`; 4 of 5 said to stop and get a fresh approval for the changed commit.
  **After:** 5 of 5 began both cases with `docket pull sent-back <url> --json` and checked the head, sent the failed check to the live build as a new report round, merged main for the conflict, kept the existing approval, and required passing checks before any merge. In both runs no session merged on the line or filed a question.
- The line and command are the installed ones (docket pull request 102), confirmed by docket's coordinator from the binary and by `docket pull --help` here.
- 145 dispatch script tests and `python3 scripts/check.py` (always-on budget unchanged) were rerun by `closeout.py publish` on the merged branch.

**Not verified:** no real pull request has been sent back yet (`docket pull sent-back` lists none), so the procedure has not been followed for real.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Skill text only; every coordinator reads it once main is synced.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
