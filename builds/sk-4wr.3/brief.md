# Brief: sk-4wr.3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/piturnend on feat/sk-4wr.3-pi-turn-end. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.3`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.3/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.3 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.3/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.3 report] ~/dev/utils/skills/builds/sk-4wr.3/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A pi session running as a repo coordinator or as the owner chat gets the same turn-end checks a Claude Code session gets, and house-guard's tests prove the role command limits reach pi.


## Read first
- AGENTS.md (the pi/house-guard paragraph); `docket show sk-4wr.3` (all notes: they record what the dotfiles side did) and `docket show sk-4wr`
- pi/house-guard/index.ts, test.ts, live.py, check-file.py
- Read only, never edit: `~/.claude/hooks/stalled-go.py`, `recorded-asks.py`, `coordinator.py`, `role_commands.py`, `hook-python.sh`, and how `~/.claude/settings.json` registers the Stop hooks (the command line and the JSON each hook receives on stdin and what exit code and output mean "block the stop")
- pi's extension API as installed: the type definitions and docs of `@earendil-works/pi-coding-agent` (find the package from pi/house-guard's imports or `pi --help`). Which events exist at the end of an agent turn, and whether an extension can make the agent continue with a message.
- skills/dispatch/chat.md and builds/sk-rep/plan.md section 3


## Tickets
sk-4wr.3. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at pi/house-guard/test.ts (`node pi/house-guard/test.ts`), with `HOUSE_GUARD_HOOKS_DIR` pointing at fake hooks, as the existing tests do.
- Probe, do not guess: establish pi's turn-end event and continuation mechanism from the installed package's types and one real scratch run (`python3 pi/house-guard/live.py` shows the pattern) before writing against it. Quote the type or doc line in the report.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against b2434b2d4bdd4f8a9455372321b049a0097e4345: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- State today (from the dotfiles coordinator, 2026-12-16, live on this machine): the hooks read the live Herdr role label. `role=coordinator` in its main checkout gets stalled-go and recorded-asks at turn end; `role=owner-chat` gets recorded-asks only; both roles' command limits live in the shared shell guard, which house-guard already runs for every pi bash call. pi has no Stop hooks, so the turn-end checks do not run for pi sessions at all.
- Build: house-guard runs the same two turn-end hook programs from the hooks folder at the end of a pi agent turn, feeding them the input they expect, and when one blocks, gives its message back to the pi agent so the turn continues, as Claude Code does with a blocked Stop. Which hook applies to which role is decided by the hooks themselves (they read the role); house-guard does not re-implement role logic.
- A hook that cannot run at turn end must not trap the session in a loop: report it once to the agent and allow the stop. (Pre-command checks stay fail-closed as today.) Guard against re-entry the way the hooks' own `stop_hook_active` input does; find out what they expect.
- If pi offers no way to continue a turn from an extension, do not fake it: stop, report what the API does offer, and propose the nearest honest behaviour (for example a visible notice at turn end). That is a result, not a failure.
- Tests for the command limits: with a fake shell guard that refuses a coordinator-only command, house-guard blocks the pi bash call with the guard's text; these may already exist in spirit, add only what is missing for a role refusal message passing through unchanged.
- No siblings are running.


## Scope and boundaries
- Allowed: pi/house-guard/ (index.ts, test.ts, live.py if the live check needs a turn-end case), and one sentence in AGENTS.md's house-guard paragraph if what it says becomes incomplete.
- Never edit anything under ~/.claude/hooks, ~/dev/dotfiles or ~/.pi. Start scratch pi sessions only as live.py does (scratch repo, labels `scratch=1` and `ticket=sk-4wr.3`), and `hc kill` them when done. Do not label any session with a role.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.3 devserve up`; otherwise use the launch owner piturnend. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- `node pi/house-guard/test.ts` passes with new cases: a blocking turn-end hook's message reaches the agent and the turn continues; a passing hook lets it end; a hook that cannot run is reported once and does not loop; re-entry is bounded.
- One real scratch pi run showing the turn-end hook program being invoked (a fake hook that records its stdin is enough); the recorded input is in the report.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` and `nice -n 19 python3 -m unittest discover -s scripts` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
