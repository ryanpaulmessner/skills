# Brief: sk-3bm

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/mergequeue on feat/sk-3bm-merge-queue. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-3bm`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-3bm --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-3bm question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-3bm/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-3bm images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-3bm/report.md, not inside this worktree. Then run `hc send t75 "[sk-3bm report] ~/dev/utils/skills/builds/sk-3bm/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
With several coordinators in one repo, only the repo coordinator merges, in the order the owner approved, and no two coordinators ever change the main checkout's Git state at the same time.


## Read first
- AGENTS.md; `docket show sk-3bm` (body and notes)
- The spec, read only: ~/dev/utils/docket/docs/specs/epic-coordinators.md decisions 13, 14, 17, 19, 20, 21 and 23, and the "Initiative coordinator lifecycle" section
- skills/dispatch/scripts/closeout.py (publish, approved, regate, retire, the publish lock near line 365 and the comment near line 459 about not blocking stop requests), ask.py `checkout_lock`, instruct.py (stop requests and their locks), launch.py (how sk-e21 reads the session scope: `coordinator_scope`, `check_scope`), sync-main.py; their tests
- skills/dispatch/closeout.md, global.md, go-queue.md


## Tickets
sk-3bm. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py and launch.py command lines with the existing fakes (git in temporary repos, fake `gh`, `hc`, `docket`). Concurrency tests use real subprocesses on real locks, as sk-e21's registration test does.
- `principles` → state-machine-skeleton for the merge queue: states, events, guards and effects as a table with a pure step, matching the existing `TRANSACTION`/`LIFECYCLE` tables.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a7749c10a2e3b5271ab51f7ac96e88a924e9a0ed: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Handover (decision 13): `closeout.py hand-over <ticket>` run by an initiative coordinator (session has a `scope` label) after the owner's Approve: it checks the approval at the pinned head with the same check `approved` uses, then records the handover as a docket note on the ticket naming the pull request URL and head, and sends one plain `hc send` to the repo coordinator if one is live (it reads it the same way sk-e21 finds peers). The note is the record; the message is only a prompt.
- Queue (decisions 13 and 20): `closeout.py queue` run by the repo coordinator lists handed-over and own approved pull requests in approval order (the approval time from `docket pull show URL --json`), each with its pinned head. `closeout.py queue --gate` merges each head with the current base in a temporary worktree in that order, cumulatively, runs the repo's gates, and prints for each: ready to merge (with the pinned `gh pr merge … --match-head-commit` command, one per pull request, as `approved` prints today) or breaks (first one that fails together; the rest after it are rechecked against base plus the passing ones). The coordinator still runs each printed merge command itself; the script never merges and never changes a reviewed head.
- Sending back: for a pull request that breaks, `queue --gate` writes a docket note on its ticket with the failing gate's log path and sends one `hc send` to its initiative coordinator if live; otherwise it reports it for the repo coordinator to handle.
- Scoped coordinators: `approved` refuses in a scoped session and says to run `hand-over`; the dotfiles guard (dot-98a, live) already refuses `gh pr merge` there, so the script refusal is the clear message, not the enforcement.
- Takeover (decision 19): `retire` run by the repo coordinator for a ticket whose build was launched by an initiative coordinator that is no longer live works as today, without sending a notice to itself; if it closes the epic's last child, print the README pass reminder `retire` already prints for an epic close. No new command.
- Lock (decision 14): one repo-wide lock for Git operations in the main checkout, taken by publish (its main-checkout parts), retire's sync, records, sync-main.py and launch's prepare/start Git work. Reuse or extend the existing locks rather than adding a third kind; keep stop requests (instruct.py) from ever waiting behind a gate: gates run outside the lock, in worktrees. A second coordinator waiting on the lock waits with a bounded timeout and a clear message, not forever.
- global.md (decision 23): one line: the global coordinator merges only for repos with no repo coordinator of their own.
- Text in closeout.md for the coordinator: `hand-over`, `queue`, `queue --gate`, in fewest words. Not skills/dispatch/SKILL.md (about 8,960 of 9,000 bytes).
- No siblings running.


## Scope and boundaries
- Allowed: closeout.py, ask.py, instruct.py, launch.py, sync-main.py, a new helper module if the queue table needs it, their tests, closeout.md, global.md, go-queue.md.
- Not ~/.claude/hooks, dotfiles or docket. Create no docket records in the real repo. Start no coordinator; fakes and scratch repos only.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-3bm devserve up`; otherwise use the launch owner mergequeue. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-3bm/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- In a scratch repo with fakes: two approved pull requests from two initiative coordinators are handed over and come out of `queue --gate` in approval order with pinned merge commands; a pair that passes alone and fails together gives the first as ready and the second as breaks, with a note and a message to its coordinator; `approved` refuses in a scoped session; two close-outs started together serialise on the lock (subprocess test) and a stop request is not delayed by a running gate; retire of an ended initiative coordinator's build by the repo coordinator succeeds and sends no notice to itself.
- With no scoped coordinators everything behaves as today (existing tests unchanged).
- Gates: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
