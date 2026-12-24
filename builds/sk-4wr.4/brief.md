# Brief: sk-4wr.4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/oneask on feat/sk-4wr.4-one-ask. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.4`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.4 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.4/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.4 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.4/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.4 report] ~/dev/utils/skills/builds/sk-4wr.4/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When the chat session and the coordinator both need the same decision from the owner, one ask record results: a single command checks the ticket's open asks and files under one lock, and both roles use it.


## Read first
- AGENTS.md; `docket show sk-4wr.4` (including its note from the model) and `docket show sk-4wr`
- builds/sk-rep/plan.md section 1 (the paragraph after the writer table)
- skills/dispatch/scripts/handoff_model.py and test_handoff_model.py: the `chat`/`coordinator` rows (ASK) and the test `test_both_roles_share_one_ask`
- skills/dispatch/scripts/closeout.py `owner_ask` (it already reuses an open question or step for a ticket): port its checks, do not fork them
- skills/dispatch/scripts/docket_query.py, loop_record.py; `docket question new --help`, `docket step create --help`, `docket question ls --help`, `docket step list --help`, `docket pull --help` (read only)
- skills/tickets/SKILL.md (one ask = one record)


## Tickets
sk-4wr.4. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the new script's command line with a fake docket, including a test that runs two filers at once.
- `codebase-design`: one deep module for "check then file", used by closeout.py and by agents.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 3cf1a5554677fbb079008be4f261988574206150: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- New script `skills/dispatch/scripts/ask.py`: `ask.py question <ticket> …` and `ask.py step <ticket> …` pass their remaining arguments to `docket question new` / `docket step create`. Under an exclusive file lock it reads the ticket's open questions, steps and open pull requests; if one exists it files nothing, prints the existing record's id and exits 0 with a first line `reused <id>`; otherwise it files and prints `filed <id>`.
- One ask per ticket is the rule being enforced: an open question, an open step, or an open pull request awaiting Approve each counts.
- The lock is a file under the repo's git common dir (not under any `docket/approvals` folder), taken with `fcntl.flock`, held only for the read and the one write, never across network waits other than the docket calls themselves. A lock that cannot be taken within a short timeout refuses; it never files without it.
- An uncertain write (docket exits non-zero after possibly writing) is not retried blindly: the next run's check finds the record if it exists.
- closeout.py `owner_ask` calls the same module instead of its own copy of the check, with behaviour unchanged for its callers (its tests keep passing).
- The reservation for a pull request before it is posted is out of scope here: note in the report what sk-4wr.7 would need.
- Standard library only, Python 3.9, starts under `python -I` (add to test_isolated_imports.py).
- Siblings running now: sk-4wr.2 (coordinator-start, orient), sk-4wr.6 (launch.py, brief-template.md), sk-4wr.7 (closeout.py publish and approved paths). In closeout.py touch only `owner_ask` and what it needs.


## Scope and boundaries
- Allowed: new ask.py and test_ask.py, closeout.py `owner_ask`, test_closeout.py, test_isolated_imports.py, one line in skills/tickets/SKILL.md or skills/dispatch/SKILL.md naming the command (budgets: dispatch SKILL.md 9,000 bytes; no description changes).
- Create no docket records in the real repo; tests use a fake docket or a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.4 devserve up`; otherwise use the launch owner oneask. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: two concurrent filers for one ticket produce one `docket question new` call and one `reused`; an open step or open pull request blocks a new question; a different ticket is not blocked; lock timeout refuses; closeout retire paths unchanged.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
