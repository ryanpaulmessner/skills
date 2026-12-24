# Brief: sk-6us

## This build
- Ticket: sk-6us
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/6us-worktrees on feat/sk-6us-worktrees
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 6us-worktrees
- Base: e6353dda7bd8b56022fedb915a328ed4284c3179
- Report: ~/dev/utils/skills/builds/sk-6us/report-r3.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
New build worktrees go under `<parent>/<repo>-worktrees/<build name>`, and a sweep removes worktrees that are merged, clean and idle. It is dry-run by default, and it keeps (with a reason) anything with local changes, unpushed commits or a live terminal. It also offers a one-time move of today's sibling worktrees.


## This round
Fix round, one Important finding from the coordinator review (`builds/sk-6us/review-r2.md`).

**The sweep removes a prepared build that is waiting for its slot.** Your real-machine dry run lists `would remove … merged into the remote base` for `sk-xr6.41-worker-scratch`, `sk-xr6.63-name-limit`, `sk-xr6.64-recovery-states` and `sk-zss.6-publish-review-fail-closed`. Each was a build `launch.py prepare` had made: worktree at the base commit, no terminal yet, a filled brief and a loop record. sk-xr6.63 and sk-xr6.64 were started minutes after your snapshot. In `worktree_sweep.py` the `merged` row comes before `recorded`, and `recorded` is only computed after the merged check returns; a branch with no commits is always an ancestor of the base.

- Keep any worktree named by a loop record's `- Worktree:` line (absolute or `~/`, expanded) unless that build's stage log has reached `end`. Check this before `merged`, and give the reason (`named by an open loop record`).
- Read the stage with the existing loop_record parser; do not parse free text.
- Retire is unchanged: it removes only its own target after its pull request merged.
- Add a CLI test with real Git: a prepared, unlaunched build at base with a loop record at `prepare` is kept; the same build after its log reaches `end` is removed.
- Rerun the read-only dry run and paste the `would remove` lines in the report. Do not apply or move anything.
- Merge local main (bc7d9a4 or later) before your final gates; `git merge-tree` shows no conflict.


## Read first
- `docket show sk-6us` in the main checkout.
- `skills/dispatch/scripts/launch.py`: where the worktree path is chosen (prepare), and every place that rebuilds or assumes it (resume, restart, round, brief rendering, agy hook install, Herdr space folders). `rg -n "parent|worktree" skills/dispatch/scripts/*.py` to find them.
- `skills/dispatch/scripts/closeout.py` `retire` (`remove_tree`, `remove_branch`).
- `skills/dispatch/recovery.md` and `launch.md` for the documented paths.
- `git worktree list --porcelain` in this repo, to see the shapes (locked, prunable, detached).


## Tickets
sk-6us

## Skills
- Use `tdd`. With throwaway repos: launch prepare puts the worktree under `<repo>-worktrees/`; resume and restart find it; and a pre-existing sibling worktree is still found (old builds keep working).
- Test each sweep keep rule: uncommitted changes, untracked files, commits not on any remote branch, a live Herdr terminal whose cwd is inside it, a locked worktree, and the main checkout itself. Each is kept with its reason. A merged, clean, idle worktree is removed, and its branch is deleted only if it is merged.
- `principles` → `state-machine-skeleton` if the sweep's keep/move/remove decision grows past a few rules: a table of rules with a pure decision function.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e6353dda7bd8b56022fedb915a328ed4284c3179: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The sweep is a new script beside the dispatch scripts (for example `sweep-worktrees.py <repo-path>`). It is a dry run by default and prints removed, moved and kept with reasons; `--apply` acts. Retire calls it for the retired ticket's worktree only. Coordinator start may run it as a dry run and print the summary.
- Never delete an unmerged branch, never use `git branch -D`, and never remove a worktree with changes or a live terminal. Use `git worktree remove` (no `--force`), plus `git worktree prune` for missing ones.
- "Merged" means the branch's tip is an ancestor of the remote work branch or default branch. Use `docket branch` for the work branch where docket is set up.
- The one-time move of today's worktrees is a `--move` mode of the same script (`git worktree move` for idle, unmerged ones). **Do not run `--apply` or `--move` on real repos in this build.** Run the dry run on this repo and on docket and dotfiles read-only, and paste its output in the report. The coordinator runs the real move later with every coordinator idle, after the owner sees the dry run.
- Herdr space folders: a build's space still nests under the repo's space. Check how launch names it and keep that behaviour.


## Scope and boundaries
Allowed: `skills/dispatch/scripts/launch.py`, `closeout.py` (retire only), a new sweep script and its tests, `test_launch.py`, `test_closeout.py`, `skills/dispatch/*.md`, `skills/dispatch/scripts/coordinator-start` (dry-run summary only).

Off limits:
- Real worktrees: no `--apply` or `--move` outside test fixtures. Main checkouts, other repos' files, docket, dotfiles.
- Running siblings: sk-4ue (`launch.py` prepare base branch, `sync-main.py`, `closeout.py` publish, integrate and retire base handling), sk-oc9 (`launch.py` prompt rendering, brief template, builder worker file). Both touch `launch.py`; keep to the path logic and expect a merge.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-6us devserve up`; otherwise use the launch owner 6us-worktrees. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-6us/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Design
None: nothing a user sees changes.

## Done when
- The finding is fixed with the test above, the worktree is clean, and these gates pass on the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- Run the gates once and report; do not chase later tip moves.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-6us --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/6us-worktrees. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
