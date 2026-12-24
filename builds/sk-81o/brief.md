# Brief: sk-81o

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/owner-steps on fix/sk-81o-owner-steps. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-81o`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-81o --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-81o question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-81o/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-81o images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-81o/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-81o report] ~/dev/utils/skills/builds/sk-81o/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When work waits on something only the owner can do (for example, running `/tight-spec` with him on a spec ticket), it is recorded as a docket step on that ticket and shows in docket's Your steps. Owner chat files such a step itself through `ask.py step`; it is never only chat text.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-81o` in the main checkout (body and the owner-answer note).
- Owner answer, question sk-q-e57ccc1c5464744d: "Owner chat files the step itself through ask.py step (one ask per ticket, like its questions)."
- `skills/dispatch/chat.md` (line 11 currently leaves steps to the coordinator), `skills/tickets/SKILL.md` (lines ~56–62: ask.py for questions and steps), `skills/to-tickets/SKILL.md`, `skills/tight-spec/SKILL.md` (handoff), `skills/dispatch/SKILL.md` **Owner asks**.
- `skills/dispatch/scripts/ask.py` (`step` subcommand) and its tests.
- The guard lives outside this repo: `~/.claude/hooks/role_commands.py` (dotfiles) blocks a bare `docket step create` outside a coordinator. Read it; don't edit it.


## Tickets
sk-81o. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
Mostly skill text: use `writing-for-agents`. If `ask.py step` needs a change to work from an owner-chat terminal, use `tdd` through `test_ask.py`. Live test sessions: every Pi model is limited today, so for test sessions follow the owner's answer to question sk-q-2a860a5fd298f16d (on sk-p8u). The coordinator will relay it. Until then, verify by inspection and `check.py`.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Owner chat files owner steps itself with `python3 ~/.agents/skills/dispatch/scripts/ask.py step <ticket> …`. The coordinator does too. A bare `docket step create` stays blocked for chat by the guard.
- `to-tickets` and `tight-spec`: when the next action is the owner's, file it as a step on that ticket.
- Only the owner completes steps. Claims, holds and launches stay with the coordinator.


## Scope and boundaries
Allowed: `skills/dispatch/chat.md`, `skills/dispatch/SKILL.md` (Owner asks lines only), `skills/tickets/SKILL.md`, `skills/to-tickets/SKILL.md`, `skills/tight-spec/SKILL.md`, and `skills/dispatch/scripts/ask.py` with its tests if needed. Off limits: `~/.claude/hooks/` (report any guard change needed), real `builds/*`, live terminals. Sibling: sk-p8u (launch.py and launch/recovery/models docs) is running; avoid those files.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-81o devserve up`; otherwise use the launch owner owner-steps. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-81o/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The four skill files agree: owner-only actions become steps, owner chat files them through `ask.py step`.
- `ask.py step` works from an owner-chat role in a scratch docket repo (or the report says exactly what the guard blocks).
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-81o --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/owner-steps. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
