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
- Write your report to ~/dev/utils/skills/builds/sk-4wr.5/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.5 report] ~/dev/utils/skills/builds/sk-4wr.5/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Round 2: instruction outcomes are recorded as ticket notes, not as lines in the loop record, so nothing this feature writes can be rejected by docket's loop reader.


## This round
Fix round 1 after coordinator review of commits dfd25f2 and 6e88064. One Important finding. It replaces a decision from the round 1 brief (outcomes in the loop record), which was the coordinator's mistake.


## Read first
- ~/dev/utils/skills/builds/sk-4wr.5/report.md
- builds/sk-4wr.5/report.md (round 1), your Risk paragraph: real docket rejects `doc show loop` for a loop file with receipts and no build fields
- Coordinator probe 2026-12-16 in a scratch repo: a loop.md holding only `- Instruction: i-1 seen lookup none` gives `docket doc show loop <id>`: "missing # Loop: header". `docket stalled` and `docket check` passed there only because the ticket had no Go; what docket does for a Go-marked ticket with such a file is unknown, and the Stop hook and go-state.py depend on `docket stalled`.
- `docket note --help`


## Tickets
sk-4wr.5. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the instruct.py, launch.py and go-state.py command lines, as in round 1.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 16e5bd69290f576c9dddfe93195929a92f6220df: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Finding (Important, Risk): an owner instruction for a Go-marked ticket that has no build yet is the common case (he tells chat to change scope before anything launches). Round 1 then creates a loop file docket cannot read, in the one place its board and the Stop hook read. Loop records belong to builds; docket owns their format.
- Fix: an outcome is one ticket note, `[instruction <id> <seen|acting|paused|done>] <evidence>`, written with `docket note` and read back. `pending`, `status`, `check_stops` and the stop handler read notes only, in note order. No instruct.py command reads or writes a loop record except the stop handler reading the current round and terminal, as before.
- Remove what only existed for loop receipts: `receipts_only`, the receipt carry-over in `launch.py prepare`, the receipt skip in go-state.py's legacy scan, the deferred loop creation. launch.py and go-state.py keep only the stop guard and the `pending_instructions` key.
- "Persist the attempt before the interrupt" stays: the `acting` note is written and read back before `hc interrupt`.
- Resume rule unchanged, now in note order: a later ordinary instruction whose `done` note follows the stop's `done` note.
- Update chat.md and the SKILL.md line only if they mention the loop for outcomes.


## Scope and boundaries
- Allowed: instruct.py, test_instruct.py, launch.py, go-state.py, closeout.py and their tests, chat.md, the one SKILL.md line. Same limits as round 1.
- Tests use fakes or scratch repos with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME. Create no docket records in the real repo. Interrupt no real terminal.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.5 devserve up`; otherwise use the launch owner instructions. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.5/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- No code path in this change writes a loop record; a test asserts that an instruction and its outcomes for a ticket with no build create no file under builds/.
- Round 1's tests pass against notes: recorded and one wake, missed wake found by `pending`, transitions follow the model, stop interrupts only the verified terminal, two matching builds refuse, a stop during a gate blocks the push, resume unblocks.
- Real docket in a scratch repo: note, pending, acting, done, status; then `docket check` passes and `docket doc show loop` for a ticket with a real loop record is unchanged.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
