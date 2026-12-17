## Summary

Close-out is three commands. The checks a coordinator used to do by eye are done by the commands, and coordinator records travel in their own pull request.

```text
closeout.py publish <ticket> --title <t> --gate '<cmd>' [--gate ...]
  refuse: no report or body; body missing the template headings or attribution; dirty worktree; default branch; no gate
  merge the default branch into the build (stop on conflict) -> commit only this ticket's report and body
  -> run every gate -> push the named branch -> reuse an open pull request or create exactly one
  prints the URL and the one line for the owner; never files a question

closeout.py retire <ticket> --close '<reason>' | --keep '<hold reason>'
  refuse: pull request not merged; no answered accept for that exact URL (repos outside docket's config: --approved-in-chat);
          hidden edits or unmerged commits in the worktree; a live child terminal
  sync-main -> close the ticket, or reopen and hold it -> preview cleanup -> remove child terminals, terminal, worktree, branch
  safe to rerun after a failure part-way

closeout.py records --ticket <id> --title <t>
  local changes under tickets/, questions/, builds/ (not evidence) -> branch chore/<id>-records -> pull request
```

Exit 0 done, 2 refused with nothing changed, 1 failed part-way with completed and remaining steps listed. dispatch Close out steps 6 to 9 now name the commands and keep the judgment text. A real untracked `.pi/` in a build worktree is treated as pi's runtime state: ignored by the cleanliness check and deleted only at retire.

## Try it

This pull request was opened by `closeout.py publish` itself, run from the build's worktree; the line the owner was sent is what it printed. After merge, from the skills checkout (reads only, prints a refusal):

```sh
python3 skills/dispatch/scripts/closeout.py retire sk-0x2 --close test
```

You should see a refusal (exit 2) naming what is missing for that ticket; nothing is changed.

## Evidence

- **Before:** about twenty hand-typed close-outs on 2026-12-13; a ticket was left "in progress" after its build was removed, and approval was checked by eye.
  **After:** 22 command-line tests against a real bare remote with fake `gh`, `hc`, `docket` and `devserve`, each seen failing first: every refusal listed above, pull request reuse, the full happy path through push, merge, sync and retirement, and a rerun after a mid-way failure.
- Review found and fixed a Critical case: `git status` hides an assume-unchanged edit and the first version would have removed the worktree with it; a test now requires refusal with the edit intact. Also fixed: a commit made after the merge now stops retirement before the ticket and terminal are touched.
- Live: this build is being closed out with the commands (publish for this pull request; retire after merge; the result is recorded on the ticket).

**Not verified:** before this live run the real `gh`, `hc` and docket writes were not exercised. Retire relies on a merge commit preserving ancestry: a squash or rebase merge stops it before the ticket is closed. A failed `records` run leaves its temporary worktree and branch for inspection.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

These commands push branches, close tickets and delete worktrees, terminals and branches. Each destructive step is guarded and none uses force.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
