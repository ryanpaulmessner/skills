# Brief: sk-4wr.5

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/instructions on feat/sk-4wr.5-instructions. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.5`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.5 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.5/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.5 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.5/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.5 report] ~/dev/utils/skills/builds/sk-4wr.5/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
What the owner tells the chat session reaches the coordinator as a recorded instruction with an id, the coordinator records what became of it, and chat can say "recorded", "seen" or "done" from the record. "Stop that build" works while the coordinator is busy with a gate, and a pending stop blocks every later launch, send, publish and install for that ticket.


## Read first
- AGENTS.md; `docket show sk-4wr.5` (including its note from the model) and `docket show sk-4wr`
- builds/sk-rep/plan.md section 2 ("Write first, wake second", "When you say stop that build") and the two sequence charts
- skills/dispatch/scripts/handoff_model.py and test_handoff_model.py (merged): states New, Pending, Acting, Paused, Done; attempt, submission and verification are separate; stop is rechecked at submission; a crash goes to Paused and only a lookup requeues it; the safety scan runs the same checks as a wake. Build to this table. If the code cannot follow it, say where and why in the report; do not quietly diverge.
- skills/dispatch/chat.md (merged): "Hand off actions" is the chat side this ticket gives a command to
- skills/dispatch/scripts/loop_record.py, go-state.py (what a coordinator reads on every wake-up), launch.py `start` (the send and launch points), closeout.py `check_publish`, `check_install`, `gates`; coordinator-start `existing` (how a role is found by label and main checkout)
- skills/dispatch/scripts/ask.py (merged): the lock and "check then write" pattern to reuse
- `hc --skill`: `hc send`, `hc interrupt`, `hc get`, labels. `docket note --help`, `docket hold --help`, `docket doc path --help`


## Tickets
sk-4wr.5. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the new script's command line with fake hc and docket, and at launch.py/closeout.py command lines for the stop guard.
- `principles` → state-machine-skeleton: reuse the model's table and `step`; the runtime calls it, it does not re-implement it.
- `writing-for-agents` for the lines added to chat.md and the dispatch text.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 16e5bd69290f576c9dddfe93195929a92f6220df: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- New script `skills/dispatch/scripts/instruct.py`, standard library, Python 3.9, starts under `python -I`:
  - `instruct.py new <ticket> --text '…' [--stop]` (chat): writes one ticket note `[instruction <id>] <text>` (a stop is `[instruction <id> stop round <n> terminal <address>] <text>`), reads the note back, prints `recorded <id>`, then wakes the coordinator for that main checkout with one `hc send <address> "[instruction <id>] <ticket>"`. The id is short, unique and generated by the script. A failed save prints `unsaved` and exits non-zero. A failed wake still prints `recorded <id>` plus a line that the wake failed: the record stands and reconcile finds it.
  - `--stop` identifies the build from the ticket's loop record (current round, terminal). Two live terminals labelled for the ticket, or a loop that does not match the live terminal: refuse with a message telling chat to file one clarifying question; write nothing, interrupt nothing.
  - `instruct.py pending [--json]` (either role): every instruction note with no final outcome, across open tickets including held and in-progress ones. This is the reconcile: it reads the records, never a wake message.
  - `instruct.py outcome <ticket> <id> seen|acting|paused|done --evidence '…'` (coordinator): appends the outcome to the ticket's loop record (`docket doc path loop <ticket>`; create the file if the ticket never had a build). Transitions follow the model's table; an illegal one is refused.
  - `instruct.py status <id>` (chat): prints the state from the records.
  - `instruct.py stop <ticket> <id>` (coordinator): under the lock, recheck the loop, live address, ticket label and worktree; `hc interrupt <address>`; read native status after; `docket hold <ticket> --reason 'Stopped on the owner's instruction <id>' --waits-on owner`; record the outcome with what was observed. The worktree is kept. If the target cannot be verified, record `paused` with the gap and the last known address and interrupt nothing.
- Stop guard: `launch.py start` (first launch and round send) and `closeout.py publish` and `install` refuse while the ticket has a stop instruction that is not `done` with a later resume. Check it at the last local step before the effect, under the same lock the stop handler takes, as the model requires. A resume is a later ordinary instruction recorded `done`; say in the report exactly what counts.
- go-state.py gains `pending_instructions` (id, ticket, kind) from `instruct.py pending`, so every coordinator wake-up reads them first. Keep the existing keys and exit codes; an old caller that ignores the new key is unaffected.
- No daemon and no timer in this ticket. The wake is the `hc send`; the safety scan is go-state.py on every wake-up and at turn end. Say plainly in the report that a coordinator with no wake-ups at all will not see an instruction until its next one, and what a timer would add.
- Chat never interrupts a build and never holds: `--stop` only records and wakes.
- Skill text: replace the prose in chat.md "Hand off actions" with the commands; one line in dispatch SKILL.md or go-queue.md telling the coordinator to act on `pending_instructions` first and record outcomes.
- Sibling: sk-3ww and sk-7gq are in review and touch only skills/tickets/SKILL.md.


## Scope and boundaries
- Allowed: new instruct.py and test_instruct.py; launch.py, closeout.py, go-state.py and their tests for the guard and the new key; test_isolated_imports.py; skills/dispatch/chat.md; at most two lines across skills/dispatch/SKILL.md (9,000 byte cap, now about 7,730) and go-queue.md. No description changes.
- Tests use fakes or scratch repos with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME. Create no docket records in the real repo. Interrupt no real terminal. Never edit anything under ~/.claude/hooks or ~/dev/dotfiles.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.5 devserve up`; otherwise use the launch owner instructions. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.5/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: new → recorded and one wake; failed wake still recorded and found by `pending`; a missed wake is picked up by `pending`; outcome transitions follow the model and an illegal one is refused; a stop for a ticket with one verified build interrupts that terminal only, holds the ticket and records the result; two matching builds → refusal, nothing written, nothing interrupted; a stop during a running gate makes the following push refuse; a duplicate wake repeats no effect; `launch.py start` and `closeout.py publish`/`install` refuse under a pending stop and proceed after a recorded resume.
- The report maps each runtime transition to the model row it implements.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
