# sk-t9u.3 — Close-out commands

Implemented and verified in temporary repos. The coordinator’s live close-out remains the ticket’s final acceptance check. No real publication, merge, preview or terminal removal attempted. No test terminals started.

- `b9509bad1e8a6719eabc9a002c13402ebc3fbbeb` — `skills/dispatch/scripts/closeout.py`, CLI tests and `skills/dispatch/SKILL.md` Close out 6–9 only.
- `ef3f0a861ad9af01f35de13bb7cddf0f51a831b7` — stop before teardown on hidden edits or unmerged commits.

`publish` brings the default branch into the build, commits only the report and PR body, runs every gate and pushes before looking up an open PR. `retire` checks merge and approval before sync, ticket disposition and ordered cleanup. `records` publishes only local tickets, questions and builds outside the evidence subtrees. The state-machine-skeleton rule shaped the three ordered plans: the first effect guards, pure `step` returns effects and distinguishes refusal from partial failure. Exit 2 means refused; 1 prints completed and remaining steps. The commands never approve or merge a PR.

## Try it

Run from `/home/rpmessner/dev/utils/skills` on the current default branch. Use the worktree copy for the first two calls because main won’t have this command until retire syncs it. First review the report and diff and write `builds/sk-t9u.3/pr.md` per `pr`, ending with `🤖 Generated with [Claude Code](https://claude.com/claude-code)` on its own line. Sync first if main is behind origin.

```sh
python3 ../skills-closeout/skills/dispatch/scripts/closeout.py publish sk-t9u.3 --title 'feat(dispatch): publish and retire builds and separate coordinator records (sk-t9u.3)' --gate 'python3 -m unittest discover -s skills/dispatch/scripts' --gate 'python3 scripts/check.py'
```

Expect tests and catalog check, the PR URL and `Review in docket’s Pull requests screen: <URL>`. Send the one line and wait. Verify Ryan’s current answered accept for the exact URL before merging with a merge commit. No merge question. Only after merge:

```sh
python3 ../skills-closeout/skills/dispatch/scripts/closeout.py retire sk-t9u.3 --close 'Verified closeout CLI against temporary Git remotes and used it to publish and retire sk-t9u.3 after approval and merge.'
```

Expect sync and docket output, `Cleaned previews for skills-closeout`, `Cleaned previews for try-it-sk-t9u.3`, branch deletion and `Retired sk-t9u.3: closed`. If interrupted after the worktree disappears, rerun via `skills/dispatch/scripts/closeout.py` in main. At epic close or session handoff only:

```sh
python3 skills/dispatch/scripts/closeout.py records --ticket sk-t9u --title 'docs(sk-t9u): publish coordinator records'
```

Expect a temporary worktree path, commit and push to `chore/sk-t9u-records`, PR URL and owner line, or refusal if nothing to publish. Review and merge separately under the same approval rule, then use sync-main.py to reconcile main. Leave local records unstaged; sync-main refuses staged collisions.

## Evidence

The new CLI tests use a real bare origin, Git checkouts and fake gh, hc, docket and devserve. Initial red runs: 8 failures without the command, then 15 failures including approval subcases before retire and records, then only the two records tests red. All 22 close-out tests now pass, including the happy path through push, merge simulation, sync, retirement and rerun. As clarified by t75, one list and exactly one create for a new PR, no create for an existing PR; a real untracked root `.pi/` is runtime state, never staged and only deleted at retirement. `git status -sb` shows only `?? .pi/` besides the branch header.

## Standards

Reviewed against `5f490f3cc23c9b5fe9d28cc18db90c77083b9f8d` and house standards. No outstanding findings. Standard library, shared sync-main default-branch and managed-path checks, command-line seam, no changes outside the three allowed files. The reference replaces the manual sequence that left tickets in progress; no behavior-study agents launched.

## Spec

No outstanding implementation findings. Verified refusals, PR reuse, failing gates and conflict retention, exact approval checks, both dispositions, preview failure recovery, cleanup and records filtering. Close out keeps human review, try-it and approval with the coordinator. Live acceptance is reserved for the coordinator, not simulated as done.

## Risk

Two findings fixed in the second commit. Critical: `git status` hid an assume-unchanged edit and the original retirement removed it. Important: a post-merge commit stopped branch deletion only after ticket and terminal teardown. Both reproduced in temporary repos before the fix. `test_hidden_edit` now requires refusal and the private edit intact; `test_post_merge_commit` requires the ticket and terminal intact after sync. `test_sync_failure_keeps_ticket_and_terminal` also verifies failure isolation. No outstanding Critical or Important findings. Safety relies on an ancestry-preserving merge; squash/rebase without ancestry stops before closing the ticket. A failed records publication leaves the printed worktree and branch for inspection, not force removal. Real gh, hc, docket writes and merge hook behavior remain untested by design.

## Final gate

`git diff --check 5f490f3cc23c9b5fe9d28cc18db90c77083b9f8d...HEAD` exited 0. All commands below exited 0:

```text
python3 -m unittest discover -s skills/dispatch/scripts
.......................................................................
----------------------------------------------------------------------
Ran 71 tests in 7.638s

OK
python3 scripts/check.py
68 skills, always-on ~2470/2500 tokens, 0 errors
(cd ../skills && docket check)
{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-8d0; owner can run docket check --clean-go --owner","stale go mark on closed ticket sk-9ro.5; owner can run docket check --clean-go --owner"]}
```
