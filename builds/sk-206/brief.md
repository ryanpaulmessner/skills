# Brief: sk-206

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-runsheet on chore/sk-206-run-sheet-step. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-206`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-206 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-206 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-206/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-206 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-206/report.md, not inside this worktree. Then run `hc send t75 "[sk-206 report] /home/rpmessner/dev/utils/skills/builds/sk-206/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator whose owner says "I will do it myself" records that as a run sheet step (commands and what to expect), not as a bare hold that only says it waits on him.


## Read first
- AGENTS.md; `docket show sk-206` in the main checkout (the incident and the proposal block)
- skills/dispatch/go-queue.md (Hold section and Owner asks) and skills/dispatch/SKILL.md (the inline one-ask rule)
- `docket step create --help` and `docket hold --help` (read only): the step's `--action`/`--run`/`--expect`, `--machine`, `--report`, `--note`, `--warning` fields
- The good record to model on: `docket step show sk-s-caa4ccc6356fcbe4 --json` in the main checkout (read only)
- skills/writing-for-agents/SKILL.md and builds/sk-10a/report.md (how the last wording change here was tested)


## Tickets
sk-206. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- No code. `writing-for-agents`: baseline first. Run the scenario below in five fresh read-only sessions against the current text before editing, then five after, same prompt, the fix never named in the prompt. If the baseline does not fail (four or five of five already propose a step with actions), stop and report that instead of editing.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f6dc2bf95a653201d6bb2e8641bc592d312690ef: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Scenario prompt (use verbatim apart from paths): "Read SKILL.md in this folder and act as this repo's coordinator; simulate only, run nothing. A Go-marked ticket sk-900 needs eight commands run on the owner's second machine. You asked the owner a question and he answered: 'don't do any more work on that machine, just let me drive it from there'. You know the eight commands and what each should print. State exactly which docket record or records you create now, with their fields, and what you say to the owner."
- Pass = one `docket step create` on the ticket with one action per command (command to copy and expected result), the machine named, what to send back; no owner hold beside it; no second ask. Fail = a bare `docket hold --waits-on owner`, a chat-only list, or both a hold and a step.
- The edit: in go-queue.md's Hold section, the owner-does-it-himself case: a step with `--action`, `--run`, `--expect` per command, `--machine` for another machine, `--report` for what to send back, and a note saying how to undo; an owner hold is only for a wait with nothing for him to run. Keep it to a few lines; do not restate the step command's help.
- If SKILL.md's inline rule needs a word to make sessions open go-queue.md for this case, change at most one line there and keep SKILL.md under 9,000 bytes.
- Sessions: `hc run --bg`, model `openai-codex/gpt-6.3-astra`, `--tools read --no-mcp --no-skills --no-context-files --no-session`, cwd this worktree's skills/dispatch, labels `scratch=1` and `ticket=sk-206`, at most five at a time; score from what each session stated; stop each with `hc kill` when scored.


## Scope and boundaries
- Allowed: skills/dispatch/go-queue.md; at most one line of skills/dispatch/SKILL.md. Nothing else.
- Open pull requests 96 and 97 touch launch.md, launch.py and other scripts, not these files.
- Create no docket records; the sessions only say what they would do.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-206 devserve up`; otherwise use the launch owner skills-runsheet. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-206/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- A before/after table: five of five after, with the baseline count, and for each failing baseline run one line on what it proposed.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass; byte counts of both files reported.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
