# Brief: sk-s2a

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/issuechat on feat/sk-s2a-issue-chat. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-s2a`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-s2a --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-s2a question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-s2a/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-s2a images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-s2a/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-s2a report] ~/dev/utils/skills/builds/sk-s2a/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The docket window's "Chat about this" can open one chat session about one ticket, in that ticket's repo space on the right machine; pressing it again returns the same chat; the chat writes only notes, questions and owner-quoted follow-ups; it ends when the ticket closes; and nothing in dispatch mistakes it for a build.


## This round
Merge main (3032fae, which has sk-3bm: merge queue, `hand-over`, one Git lock per checkout via `ask.git_lock`) into this branch and resolve the conflict in closeout.py; your review passed otherwise. Keep both: sk-3bm's lock and queue code, and your issue-chat retire step and build filters. Retire's issue-chat removal must run where sk-3bm's retire now does its terminal work (inside or outside the Git lock as sk-3bm decided for terminal removal). Check that sk-3bm's new peer discovery (`launch.py`, shared with close-out) also skips `role=issue-chat`. Commit the merge on this branch (a normal merge commit, no rebase). If skills pull request 147 (approved_at fix) has merged by then, merge main again.


## Read first
- AGENTS.md; `docket show sk-s2a`
- Docket's input, read only: ~/dev/utils/docket/builds/docket-tn7/report.md, section "Skills ticket input and remaining work"
- skills/dispatch/scripts/coordinator-start (roles, `CHAT_PROMPT`, `existing`, `verified_terminal`, the lock in `main`, `--pair --headless --json` and sk-dt7's `--expect` path, `rename_tabs`, scope handling from sk-e21) and test_coordinator_start.py
- skills/dispatch/chat.md (owner chat rules: the issue chat's rules derive from these)
- Every reader of `ticket=<id>` terminals: launch.py `available` (refuses a launch when any live terminal carries the ticket label), go-state.py, closeout.py retire (`remove_terminals` and the `scratch=1` sweep), skills/orient/SKILL.md


## Tickets
sk-s2a. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the coordinator-start, launch.py, go-state.py and closeout.py command lines with the existing fakes.
- `writing-for-agents` for the issue chat's rules file: name the failure (a chat that launches or steers builds, or writes outside its ticket), pick the form, one lookup check.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a7749c10a2e3b5271ab51f7ac96e88a924e9a0ed: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Call shape: `coordinator-start <repo> --issue <ticket> --headless --json` prints one JSON object `{"chat":{"address":"tN","role":"issue-chat","ticket":"<id>"}}`; `--issue <ticket> --focus` focuses it with the app. Starting nothing when one is live (one per repo and ticket, checked under the existing launcher lock, so repeated presses never make two). `--issue` refuses `--pair`, `--global`, `--scope`, `--expect` and `--resume-from`. The ticket must exist in that repo (`docket show`) and not be closed.
- Labels: `role=issue-chat`, `ticket=<id>`, `herdr.space=<the repo coordinator's space if live, else the repo name as owner chat does>`. Tab name `chat <id>`. Same agent and model options as owner chat.
- First prompt: names the ticket and points to the rules file; it tells the chat to read its ticket's records with docket's own commands (ticket, notes, linked questions, steps, pull requests, build documents). The launcher writes no file in the repo.
- Rules file `skills/dispatch/issue-chat.md`: talk about this ticket only; may `docket note` its ticket, `docket question new --ticket <id>`, and file new tickets only with the owner's quote (`--owner-request`, as chat.md describes); everything else in chat.md's last paragraph is left to the coordinator, plus no launches, build messages, interrupts or holds. Answers cite records as chat.md says.
- Not a build: launch.py `available`, go-state.py and retire's sweeps ignore a terminal labelled `role=issue-chat` when looking for builds (a live issue chat never blocks a launch of its ticket, never counts as building, never makes a claim look owned). Orient lists issue chats separately from builds.
- Retirement: `closeout.py retire --close` ends (kill, then rm) the ticket's live issue chat after the merge checks, reported as its own line; `--keep` leaves it. A ticket closed some other way: orient reports a live issue chat on a closed ticket as stale.
- Far machine: the same command runs on the other machine through docket's route (sk-dt7's headless path is the model); nothing machine-specific in skills.
- Docket's side (capacity, "claimed, nothing running") is docket's; report what you found it does with a `ticket=` terminal that has `role=issue-chat`, read only.
- Running sibling: sk-3bm (`mergequeue`) is changing closeout.py, launch.py and ask.py. Keep your edits in those files small and local (the build filters, one retire step) so the merge is small.


## Scope and boundaries
- Allowed: coordinator-start, launch.py, go-state.py, closeout.py, their tests, skills/dispatch/issue-chat.md (new), chat.md only for a pointer if needed, skills/orient/SKILL.md, skills/dispatch/launch.md or closeout.md for one line each. Not skills/dispatch/SKILL.md (near its byte budget).
- Start no real chat or coordinator; fakes only. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-s2a devserve up`; otherwise use the launch owner issuechat. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-s2a/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- No conflict markers; `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass.
- Report what you changed in the resolution, briefly.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
