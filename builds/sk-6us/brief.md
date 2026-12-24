# Brief: sk-6us

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/6us-worktrees on feat/sk-6us-worktrees. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-6us`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-6us --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-6us question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-6us/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-6us/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-6us images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-6us/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-6us report] ~/dev/utils/skills/builds/sk-6us/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
New build worktrees go under `<parent>/<repo>-worktrees/<build name>`, and a sweep removes worktrees that are merged, clean and idle. It is dry-run by default, and it keeps (with a reason) anything with local changes, unpushed commits or a live terminal. It also offers a one-time move of today's sibling worktrees.


## Read first
- `docket show sk-6us` in the main checkout.
- `skills/dispatch/scripts/launch.py`: where the worktree path is chosen (prepare), and every place that rebuilds or assumes it (resume, restart, round, brief rendering, agy hook install, Herdr space folders). `rg -n "parent|worktree" skills/dispatch/scripts/*.py` to find them.
- `skills/dispatch/scripts/closeout.py` `retire` (`remove_tree`, `remove_branch`).
- `skills/dispatch/recovery.md` and `launch.md` for the documented paths.
- `git worktree list --porcelain` in this repo, to see the shapes (locked, prunable, detached).


## Tickets
sk-6us. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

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

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass. The dry-run output for skills, docket and dotfiles is in the report, with counts of remove, move and keep and a reason for each keep.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-6us --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/6us-worktrees. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
