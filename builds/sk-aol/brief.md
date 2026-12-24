# Brief: sk-aol

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/specified on feat/sk-aol-specified-look. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-aol`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-aol --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-aol question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-aol/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-aol images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-aol/report.md, not inside this worktree. Then run `hc send t75 "[sk-aol report] ~/dev/utils/skills/builds/sk-aol/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A ticket whose look the owner specified in his own words builds without a mockup round: the build gets his words in its brief, and publish still demands before and after pictures.


## Read first
- AGENTS.md; `docket show sk-aol`
- skills/dispatch/launch.md (the Design rule: design round, real build, visible after launch) and skills/dispatch/closeout.md step 3
- skills/dispatch/scripts/launch.py (how `## Design` lines are validated and recorded in the loop, `design` verb, `--self --design`) and closeout.py (`publication_design`, `check_captures`, `prepare_pictures`, `verify_images`) with their tests
- Real docket, in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME: `docket new --help`, then create a ticket whose `## Visual change` is `Specified` followed by `> ` quote lines, and read `docket show <id> --json` and `docket ready --go --json` for it. Record the exact `visual`, `visual_quote` and pickup values in the report. The docket coordinator says: `visual` is 'no' | 'yes' | 'specified' | null, `visual_quote` is one string with newlines or null, the design label is refused with Specified, pickup is unclaimed like a non-design ticket.


## Tickets
sk-aol. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the launch.py and closeout.py command lines with the existing fakes; make the fake `docket show` return what the real probe returned, not what this brief says.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 27c734d83a2b6b2051fdf32fb2203fab050dea37: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner approved this (docket-q-b7a29bbe65677737, cut 11). Shape agreed with the docket coordinator.
- A third Design line, exactly `Specified: the owner described the look`. launch.py accepts it under `## Design` (and as `--design specified` for `--self`) only when `docket show` says `visual: specified` for that ticket; it then writes the line into the brief followed by the quote from `visual_quote` as Markdown quote lines, so the coordinator does not retype it. With `--also`, each ticket gets its own line: specified, a design pick, or none, as each ticket requires.
- `None: nothing a user sees changes` is refused for a specified ticket, and `Specified` is refused for a ticket that is not. A ticket with the design label still needs the round and the pick; nothing about that path changes.
- Publish for a specified build: require the Visual change lines in the body and the before and after pictures through the evidence manifest (`builds/<primary>/evidence/manifest.json`, merged in sk-ofu) with at least one row per specified ticket; require no question, proposal hash or option. Do not apply the "keys must match the selected option's changes" rule: there is no option.
- A build launched as `None` that turns out visible keeps its existing rule; a specified ticket never takes that path.
- Text: one sentence each in launch.md's Design rule and closeout.md step 3. Do not add to skills/dispatch/SKILL.md; it is at about 8,960 of 9,000 bytes.
- No siblings are running.


## Scope and boundaries
- Allowed: launch.py, closeout.py, loop_record.py if the Design line parser lives there, their tests, launch.md, closeout.md, brief-template.md if the Design slot text needs the third form.
- Never push or touch a real pull request or the real pr-assets branch. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-aol devserve up`; otherwise use the launch owner specified. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-aol/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests: a specified ticket launches with the quote in its brief and no design question; `None` for it is refused; `Specified` for a plain or design-labelled ticket is refused; its publish refuses without a manifest row and passes with one; a design-labelled ticket's launch and publish behave as before.
- The real docket probe values are in the report.
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
