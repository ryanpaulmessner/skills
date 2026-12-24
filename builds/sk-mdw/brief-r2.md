# Brief: sk-mdw

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/pairfocus on feat/sk-mdw-pair-focus. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-mdw`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-mdw --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-mdw question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-mdw/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-mdw images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-mdw/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-mdw report] ~/dev/utils/skills/builds/sk-mdw/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Focusing a repo from docket starts or reuses both its sessions and opens chat, and each tab in the space says which role it holds.


## This round
Fix round 1 after coordinator review of 2858c15. One Important finding; everything else is accepted.

**Important: the "split tab" skip would leave the owner's real chat tab unrenamed.** The real skills space right now (`herdr-app ls`, read by the coordinator): tab `adopt:tb:t2b8` holds the chat terminal t2b8 and a second pane, terminal t2bc, with `app: null` and no name: a plain shell the owner opened beside chat. Your rule skips any tab with more than one terminal, so the one case in front of us gets no role name. My brief's wording ("never rename a tab holding anything other than that session") caused this; the intent was never to rename a tab that holds another agent session.

Fix: rename a tab when the paired session is in it and no other terminal in it is an agent session (any other terminal with a non-null `app`, or labelled `role=…` or `ticket=…`). Plain shells beside it do not stop the rename. A tab holding another agent session is still skipped. Add tests for: session plus a plain shell (renamed); session plus another agent (skipped).

Also note in the report how the existing names arose: the real tabs are already called `skills-coordinator` and `skills-chat` (from `herdr-app ls`, tab `name`) while the terminals are named `skills` and `skills-chat`. Find out from `herdr-app --skill` or `commands` whether Herdr derives a tab name from anything, so the report can say whether the new names replace a derived name or one someone set by hand. Read only.


## Read first
- AGENTS.md; `docket show sk-mdw` (the body is the spec; the docket coordinator confirmed these reply shapes work for docket as written, and docket-tc8 depends on them)
- skills/dispatch/scripts/coordinator-start (`main`, `ensure`, `existing`, `pair_space`, `pair_plan`, `start`, `focus`, the argument refusals at about lines 279-292) and its tests (find them with `rg -l coordinator-start skills/dispatch/scripts`)
- `herdr-app --skill`, `herdr-app commands` (the `tab.rename` entry: its arguments and how a tab id is found), `herdr-app ls`
- `hc --skill`, `hc get --help` (the `where` label, e.g. `skills / 2`)


## Tickets
sk-mdw. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the coordinator-start command line with the fakes its tests already use for `hc` and `herdr-app`.
- Probe, do not guess: read the real `herdr-app ls` output and `herdr-app commands` for `tab.rename` before writing against them. Rename nothing real; the probe is read only.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 4ec5b6ca62d0305541caf038ec5976da68e8c831: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- `coordinator-start <repo> --pair --headless --json`: ensure both roles without the window (reuse live ones, start what is missing in one `herdr.space`, same rules as `--pair` today) and print exactly one JSON line: `{"coordinator":{"address":"…","role":"coordinator"},"chat":{"address":"…","role":"owner-chat"}}`. `--headless --json` without `--pair` keeps printing `{"address":"…"}`. `--resume-from` keeps its current rules and applies to the coordinator only.
- `coordinator-start <repo> --pair --focus --expect ADDRESS`: ADDRESS must be that repo's live coordinator, else refused as today. Start chat in the same space if missing, then focus chat. Output human-readable as today. Without `--pair`, `--focus --expect` is unchanged.
- Tab names: `coordinator` for the coordinator's tab and `chat` for chat's, set when the window is available, both at start and for sessions already live when paired. Use `herdr-app do tab.rename`. Without the window (headless, or the app unavailable), skip renaming silently apart from the existing "herdr-app unavailable" line; renaming never makes the command fail. Never rename a tab holding anything other than that session.
- Exit codes unchanged. The duplicate refusal stays.
- `--pair` with `--global` stays refused.
- Update the one line in skills/dispatch/chat.md or launch.md that describes `--pair`'s refusals, if any does. Not skills/dispatch/SKILL.md (about 8,960 of 9,000 bytes).
- No siblings are running.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its tests; the lines named above.
- Live sessions here: this coordinator (t75, skills space) and the owner's chat (skills-chat tab of the skills space). Do not focus, rename, start, stop or send to them. A real-window check, if you want one, uses a scratch repo of your own and terminals labelled `scratch=1` and `ticket=sk-mdw`, killed when done; rename only tabs you created.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-mdw devserve up`; otherwise use the launch owner pairfocus. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-mdw/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The two new tests pass and the earlier ones still do.
- Gates for the touched paths: `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (set TMPDIR inside the worktree again if /tmp is short).
- Small: write the report in the `pr` skill's shape followed by `## Review notes`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
