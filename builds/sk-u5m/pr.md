## Summary

A build that reports with no code change (research, a cause write-up) can now be closed out cleanly. Found on sk-oa3, whose idle terminal and worktree are still there.

```diff
 go-state.py  unreported
   in-progress ticket with a current report and no open pull request → listed
+  unless the ticket already waits on someone:
+    an open question or an open step for it, or
+    a hold on the owner or on a ticket that is not closed

 closeout.py retire <ticket>
-  always needs a MERGED, approved pull request for the branch
+  branch still at its recorded base SHA and worktree clean:
+    skip the pull request and merge checks, run the rest
+    (ticket, previews, terminals, worktree, branch)
+    prints "retired a build with no changes"
+  branch with commits and no merged pull request → refused, as before
```

## Try it

After merge the coordinator retires the sk-oa3 build with this command; its terminal t1n3 and the `skills-plugindialog` space should disappear from Herdr:

```sh
python3 skills/dispatch/scripts/closeout.py retire sk-oa3 --close 'closed by the owner's answer; no code change'
```

## Evidence

- **Before:** the real wake-up check listed sk-oa3 as unreported on every run although its question was open; `retire sk-oa3` stopped at "no pull requests found for branch".
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 178 tests, OK (rerun by the coordinator). Covers: open question, open step, owner hold and open-ticket hold not listed; answered question, done step, hold with no target and hold on a closed ticket still listed; no-change retire with `--close` and with `--keep … --question`; a branch with a commit still refused; a dirty worktree refused; a moved branch tip stops branch deletion.
- `python3 scripts/check.py` → 68 skills, 0 errors.

**Not verified:** the real retire of sk-oa3, which runs after merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

The wake-up check makes two more docket reads per run (questions and steps); a failed read exits 1 (unknown) like the others. Retire without a pull request applies only when the branch tip equals the base SHA recorded at prepare, so work can't be dropped by it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
