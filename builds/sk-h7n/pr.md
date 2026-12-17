## Summary

In a repo whose pull requests go into an integration branch (docket today), the house tools now publish, check approval, sync, write records and retire against that branch instead of the default branch. A repo with no setting behaves exactly as before.

```text
sync-main.py  branches(checkout)       the one place the base is read
  docket branch --json   →  {"work_branch": "...", "default_branch": "..."}
  old docket ("unknown command 'branch'")  →  default branch for both, as today
  any other failure, a malformed reply, a branch origin no longer has  →  refuse

launch.py     a build branch may be neither the default nor the work branch;
              a new build starts from the work branch's fetched tip
closeout.py   publish, captures, existing-PR check, approved, retire, design-round
              history and records all use the selected base
sync          the main checkout stays on the default branch; nothing is moved or staged
              for the work branch; record copies identical to the work branch are
              reported and left out of the next records pull request
```

Your answer on docket's question (the setting lives on main and is read from GitHub's copy of main) needs no change here: this side only reads what `docket branch --json` prints. Until docket ships that follow-up and the one-line setting lands on its main, docket's main checkout still answers `main` and nothing changes there.

This branch has main merged in (pull requests 98 to 100); `start` keeps the work-branch check ahead of the round check added by sk-etu.

## Evidence

- **Before:** `closeout.py publish` in docket would have merged main into the build and opened the pull request against main; every docket pull request this session was opened by hand.
  **After:** tests on real git repos whose work branch differs from origin's default, each failing first: publish merges and targets the work branch; `approved` and `retire` accept a pull request into it and refuse one into main; sync leaves the main checkout's files, index and HEAD untouched; records leave out copies already on the work branch; a deleted work branch, a malformed reply and a worktree from another repo all refuse.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 255 tests OK on the merged branch, under the current Python and under 3.9; `scripts/check.py` 0 errors.

**Not verified:** the real thing in docket. The docket coordinator publishes the next docket build with `closeout.py` once docket's read is live and reports back (ticket sk-2ig).

## Merge Danger

**Door:** two-way

**Blast Radius:** close-out

The base is what every refusal compares against. A wrong setting would open pull requests against the wrong branch; the tools refuse when the named branch is missing on origin, and neither protected branch is ever pushed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
