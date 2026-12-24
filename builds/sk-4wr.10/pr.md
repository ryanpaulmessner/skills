## Summary

Fixes a defect from pull request 122, merged earlier today: once another merge moved main, the merge check refused every open pull request and `regate` could not clear it.

```diff
 closeout.py approved <ticket>
-  gate record base == fetched base tip == GitHub's baseRefOid
+  gate record base == fetched base tip

 closeout.py regate <ticket>
-  refuse unless GitHub's baseRefOid == fetched base tip   ("base moved during lookup; retry regate")
+  (check removed)
```

GitHub's `baseRefOid` is the base commit as of the pull request's last head push. It does not follow the base branch. The fetched tip of the base branch is the value that matters, and it was already being compared.

## Evidence

- **Before:** pull request 123, main at `16e5bd6`, GitHub still reporting base `c9c24ab`. `closeout.py regate sk-3ww …` refused twice with `base moved during lookup; retry regate`.
  **After:** the same command from this branch ran both gates on a trial merge and wrote the record (base `16e5bd6`, tip `017b6e5`), and `closeout.py approved sk-3ww` printed `gh pr merge 123 --merge --repo rpmessner/skills --match-head-commit 017b6e5…`. I have not run that merge; it waits for this fix to land.
- Tests: the fake forge now reports a stale base, as GitHub does. With that change alone 7 tests failed with the refusal above; with the fix all 125 closeout tests pass. One case is inverted on purpose: a stale `baseRefOid` with a correct record now passes, and a record naming the wrong base asks for `regate`.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: passes, also under Python 3.9 (run by publish).

Why the tests missed it: they modelled GitHub's answer from the field name instead of from a real reply. The same mistake as sk-kle.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

Until this merges, any repo using `closeout.py approved` cannot merge a build pull request whose base has moved since it was published. This change only removes a comparison; the head and approval checks are untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
