## Summary

The skills' merge check now allows a merge only on docket's single approval record. The approval question, its history and chat approval are no longer read.

**Held for the docket cutover: approve it with the docket and dotfiles pull requests; it merges in step with them and is switched on last. Nothing may be pushed here after the Approve.**

```diff
 closeout.py approved <ticket>
+closeout.py approved --pull <url>          # records pull requests, no build loop
-  gh pr view → live head, OPEN
-  docket question ls → answered accept, URL in evidence, last history entry at that head
-  outside docket config → --approved-in-chat
+  repo must be in docket's repos; pull URL must match the checkout's one GitHub origin
+  gh's target repo must be that same repo
+  docket pull show <url> --json   (10 s limit)
+    the only allow: exit 0 and exactly
+    {"version":1,"pull":"<url>","head":"<40 hex>","approved":true,"reason":"owner_approved"}
+    anything else refuses: approved false, null or stale head, other version or reason,
+    extra/missing/duplicate key, two objects, trailing text, the old nested shape,
+    non-zero exit (even with empty stderr), timeout
   → prints: gh pr merge <n> --merge --match-head-commit <head>

 closeout.py retire <ticket>
-  re-reads the approval of the merged pull request
+  authorizes nothing: checks MERGED, branch and base, and that the reviewed
+  commit is in synced main (docket's record is for OPEN pull requests only)
```

Two behaviour changes to know:

- `--approved-in-chat` is gone. In a repo outside docket's config an agent can no longer merge; the owner line says to add the repo to docket and press Approve there.
- Watch-only repos stay refused, as docket's contract requires.

## Evidence

- **Before:** with docket's new record and no approval question, `approved` refused with "no answer"; with an empty record and a matching answered question it printed a merge command.
  **After:** the exact record prints the pinned command; the matching question alone refuses.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 212 tests OK (rerun by the coordinator). 44 fixture cases, expected and observed verdicts listed in `builds/sk-vyt/report.md`: 3 allow, 1 retire, the rest refuse.
- Review fix in the build: a different `gh` default repo (or `GH_REPO`) could have pointed the printed pull request number at another repository; now refused before the lookup.
- `python3 scripts/check.py` → 68 skills, 0 errors; dispatch SKILL.md 9,751 of 9,800 bytes.
- `rg` finds no remaining reader of question history for merge approval in `skills/` or `pi/`.

**Not verified:** anything against the real new docket: the installed `docket pull show` still answers in the old shape, which this check refuses by design. Docket's comparison run across both guards happens after install. A simulated old-style hook in `pi/house-guard/test.ts` (line 443, test only) is left for a separate ticket.

## Merge Danger

**Door:** two-way

**Blast Radius:** every merge

Once this is live (when the main checkout is updated, not at the GitHub merge) and until docket's new writer is installed, every coordinator merge through `closeout.py` is refused. That is why it is switched on only on the docket coordinator's word. Rolling back is returning the main checkout to the previous commit.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
