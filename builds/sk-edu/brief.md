# Brief: sk-edu

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-ticketparts on feat/sk-edu-ticket-approval-parts. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-edu --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-edu question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-edu/report.md, not inside this worktree. Then run `hc send t75 "[sk-edu report] /home/rpmessner/dev/utils/skills/builds/sk-edu/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Every ticket the skills file or edit in a docket repo carries docket's required approval parts, so nothing here is refused once docket pull request 180 is installed: the skill text tells agents how, the sync script and the tests produce such bodies.


## Read first
- AGENTS.md; `docket show sk-edu` in the main checkout (the ticket itself is written in the new form: use it as one worked example)
- Docket's side, read only: /home/rpmessner/dev/utils/docket/builds/docket-yvy/report.md, section "External callers to route" (proposed wording for skills/tickets/SKILL.md, the dispatch pointer and an example body for the close-out test)
- The new docket's own words, from the test binary (see Decisions): `docket new --help`, `docket update --help`, `docket --skill`
- Every caller here: `rg -n "docket new|docket update|docket reopen|TICKETS new|TICKETS update" skills scripts pi AGENTS.md README.md`. Known: skills/tickets, dispatch (line 63, Next Go), to-tickets, lessons, orient, skills-sync, wayfinder SKILL.md; scripts/sync.py (`--file-tickets`) and scripts/test_sync.py; skills/dispatch/scripts/test_closeout.py near line 385 (runs the real `docket new` in a scratch repo)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-edu. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at scripts/sync.py's command line and at the close-out test's scratch repo.
- `writing-for-agents`: one scenario, fresh sessions 5 before / 5 after (see Done when), no scenario commands executed, wording free of the scenario.
- For the red: run the new docket binary against an old-style body and keep its refusal text.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c265a8f9ad291fc2db89e4852761e2dd05745c65: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Test binary of docket's pull request 180 build: /tmp/claude-1000/s/154433767668/scratchpad/docket-180. Use it ONLY in a scratch repo with a temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME (put a directory holding a `docket` symlink to it first on PATH for those commands). Never run it in a real checkout or with the owner's config. The installed `docket` stays the default everywhere else.
- The parts, exact headings, in this order, before Notes: `## For you`, `## Why now`, `## Touches`, `## Leaves alone`, `## How to check`, `## Risk or cost`, `## Visual change` (answer Yes or No; Yes requires the `design` label among the ticket's labels; No must not carry it). Confirm against the binary's help; the binary wins over this list and over docket's report, and you say where they differ.
- One source of truth: the rule and the headings live in skills/tickets/SKILL.md (docket section only; foreman repos keep their verbs and are not changed). Every other skill points there in a clause instead of repeating the list. Start from docket's proposed wording, shorten where it repeats `docket new --help`.
- Editing: before `docket update <id> --body`, read `docket show <id>` and keep Notes and existing labels; on a refusal fix every gap it names in one go.
- lessons skill: its `check:` / `blocks:` / `passes:` proposal block goes under `## How to check` (or where it fits best), not in place of the parts.
- scripts/sync.py `--file-tickets`: generate a complete body (For you: what upstream changed and what decision is asked; Touches: the skill and source; Visual change: No).
- Tests must pass against BOTH the installed docket and the 180 binary; the suite itself keeps using whatever `docket` is on PATH.
- Bodies must be honest and specific; no placeholder text such as "n/a" under every heading. Where a part truly has nothing, say so in a few words ("Nothing else is affected").


## Scope and boundaries
- Allowed: skills/tickets/SKILL.md, skills/dispatch/SKILL.md (9,763 of 9,800 bytes: stay within the cap), skills/to-tickets, lessons, orient, skills-sync, wayfinder SKILL.md; scripts/sync.py, scripts/test_sync.py; skills/dispatch/scripts/test_closeout.py (the fixture ticket only); catalog.toml provenance only if scripts/check.py requires it.
- Not allowed: closeout.py, launch.py, go-state.py, pi/, anything in docket or dotfiles.
- No sibling builds are running in this repo. Another ticket (sk-mt0) will change go-state.py and dispatch SKILL.md's Go queue lines soon; keep your dispatch edit to line 63's pointer.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-edu devserve up`; otherwise use the launch owner skills-ticketparts. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-edu/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Red, kept in the report: the 180 binary refuses an old-style body from each kind of caller (sync script, close-out fixture, a body written from today's tickets skill), with its refusal text.
- Green: in a scratch store with the 180 binary, `docket new` accepts the body from scripts/sync.py `--file-tickets`, the close-out test fixture, and one body written by following the changed tickets skill; a `docket update --body` following the skill keeps Notes and labels.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` and the scripts/ tests pass twice: with the installed docket, and with the 180 binary first on PATH under a temporary HOME/XDG (state both results; if a test cannot run under the scratch HOME say which and why).
- Fresh sessions: given only the tickets skill, asked to file a small non-visual chore and one small visible copy change. Count bodies with all parts in order and the right Visual change answer and label. Target after: 5 of 5.
- `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated for each skill file touched; always-on token total unchanged or lower.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
