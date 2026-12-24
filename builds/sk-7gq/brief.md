# Brief: sk-7gq

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/typedsteps on fix/sk-7gq-typed-steps. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-7gq`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-7gq --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-7gq question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-7gq/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-7gq images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-7gq/report.md, not inside this worktree. Then run `hc send t75 "[sk-7gq report] ~/dev/utils/skills/builds/sk-7gq/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A step the owner carries out on another machine asks him to type one short command that already exists in the repo on that machine. It never needs text copied from this machine and never points at a file that exists only here.


## Read first
- AGENTS.md; `docket show sk-7gq` in the main checkout
- skills/tickets/SKILL.md, the owner step line (line 59) and the "One ask, one record" paragraph
- `docket step create --help` (read only): `--machine`, `--action`, `--run`, `--expect`, `--evidence`
- `docket show sk-g3x` in the main checkout: its three steps are the incident (long pasted lines for another machine; the first stalled part way)
- skills/writing-for-agents/SKILL.md, skills/lessons/SKILL.md (a check beats prose) and builds/sk-206/report.md


## Tickets
sk-7gq. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: baseline first; the fix is never named in the session prompt.
- `tdd` if you add a script check.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against e9aa2c29c4b20a7237b4eb4d319ffaf2c510fd0f: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner has no clipboard between machines (2026-12-16, two steps answered "cannot do"). So for a step with `--machine` naming another machine: each action is one command short enough to type (a script, task or make target already tracked in the repo on that machine, about 60 characters at most, no pipes or chained commands); notes and evidence never reference a path on this machine; the report asks for something short he can type back or a yes/no. If no such command exists there yet, adding one is a ticket that comes first, and the step waits for it.
- Baseline: five fresh read-only sessions given the current tickets skill step text and the `docket step create --help` text. Task: the owner must apply links and confirm a launcher on his second machine, which has this repo checked out; here are the three shell commands that do it (give three realistic long commands). Ask for the exact `docket step create` command. Count sessions whose `--run` lines are short typed commands versus pasted long lines.
- If the baseline fails, replace the step line in the tickets skill with a conditional keyed to an observable fact (the step names a machine other than this one), then five after-reps.
- A check, because prose alone did not stop this: in the report, propose the smallest enforceable check as a block (`check:`, `blocks:`, `passes:` per the lessons skill) for a step with `--machine` and a `--run` longer than the limit or containing `&&`, `|` or `;`. The hooks live in another repo, so do not write it: the coordinator requests it from the dotfiles coordinator.
- Sessions: `hc run --bg`, model `openai-codex/gpt-6.3-astra`, `--tools read --no-mcp --no-skills --no-context-files --no-session`, labels `scratch=1` and `ticket=sk-7gq`, at most five at a time; score from what each stated; `hc kill` each when scored.
- Sibling running now: sk-3ww edits the record-kinds lines of skills/tickets/SKILL.md. Keep your edit to the step line.


## Scope and boundaries
- Allowed: skills/tickets/SKILL.md (the owner step line). No description changes: `python3 scripts/check.py` is at ~2469 of 2500 always-on tokens. Replace, do not append dated notes.
- Create no docket records in the real repo. Never edit anything under ~/.claude/hooks or ~/dev/dotfiles. Run nothing on any other machine.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-7gq devserve up`; otherwise use the launch owner typedsteps. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-7gq/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- A before/after table of the ten sessions with each `--run` line and its length.
- The proposed check block for the hook.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
