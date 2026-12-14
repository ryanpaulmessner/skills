## Summary

Close-out covers a change the coordinator makes itself, reads as one line per step, and keeps a corrected pull request body in step with the pull request.

```text
launch.py prepare <ticket> --self --name <name> --branch <type/ticket-slug>
  worktree + branch + loop record marked "Author: coordinator"; no brief, no terminal, no report
  launch.py start refuses such a record
  a second change for the same ticket takes the next round's document names; the first's are untouched

closeout.py publish | retire on that record
  same body checks, gates, merge and approval checks; the terminal steps are skipped only for "Author: coordinator"
  a build record with no Terminal still refuses

closeout.py output
  one line per step: step, target, result; child output shown only when that step fails
  publish rerun with a changed builds/<ticket>/pr.md: commit, gates, push, one gh pr edit; never a second pull request
  an unchanged rerun leaves edits made on GitHub alone

closeout.py retire with --also tickets
  closes or keeps every ticket in the record with the same reason; --only-primary for one
```

## Try it

Nothing to run by hand before merge. After merge, the coordinator publishes and retires one real change of its own with it and records the output on sk-nda.8.

## Evidence

- **Before:** pull requests 43 and 46 were published and cleaned up by hand because `closeout.py` refused a change with no build; `retire` printed whole JSON documents between its lines; pull request 45's corrected body was pushed by hand.
  **After:** tests in temporary repos with a bare remote, every loop record written by `launch.py`, each seen failing first: self prepare, publish and retire with no `hc` call; `start` refuses a self record; a second change leaves the first's documents byte-identical; exact success lines; child output on a failing step; a changed body gives exactly one edit and no create; `--also` tickets closed.
- Review fixed two risks, both reproduced first: whitespace inside one `--also` argument could become extra tickets at retire, and comparing with the remote body alone could overwrite a later edit made on GitHub.
- 111 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch before it opened this pull request.

**Not verified:** no real coordinator-authored change has gone through it yet, and the real `gh pr edit` path has only run against a fake. Both tickets stay open until the live check.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

`retire` now skips terminal removal for records marked as the coordinator's own; the mark is written only by `prepare --self`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
