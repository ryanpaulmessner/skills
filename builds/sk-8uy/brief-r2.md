# Brief: sk-8uy

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/spec-ticket on fix/sk-8uy-spec-ticket. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-8uy`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-8uy --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-8uy question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-8uy/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-8uy/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-8uy images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-8uy/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-8uy report] ~/dev/utils/skills/builds/sk-8uy/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A project-size spec in progress is visible in docket from sizing onwards. `tight-spec` opens one spec (decision) ticket when it sizes a project. Any interview question the owner may answer away from chat is filed as a docket question on that ticket, and owner-only steps are filed as steps. Build tickets still wait for spec approval.


## This round

Review of fc4d892 found one Important issue and one cleanup. The tight-spec changes are good and stay.

1. **Important: `to-tickets` should turn the `Spec:` ticket into the epic, not close it and link around it.**
   - Today, sk-xr6 (`Spec: Open Factory Spec drives the work`) was published exactly that way by docket-chat under `to-tickets`' existing "existing ticket becomes epic" rule: `docket update sk-xr6 --type epic`, with the 7 build tickets as its children `sk-xr6.1`–`.7`. The approval questions stay attached to the epic.
   - Your edit makes the decision ticket a separate record that is closed on approval, with build tickets `--related` to it. That leaves two records per project and contradicts what the owner saw today.
   - Change `to-tickets` §0 and §6, and `tight-spec` §5 if it mentions it: on approval, the `Spec:` ticket becomes the epic (`docket update <spec-id> --type epic`, retitled without the `Spec:` prefix if the epic title differs), and the build tickets are filed as its children. Nothing is closed at approval.
   - Check against `docket update --help` that `--type` and title changes work, the way they did for sk-xr6.
   - Rerun a short live check (5 sessions on `anthropic/claude-sonnet-5-5`) for the hand-back: 5/5 convert the spec ticket to the epic and file children under it.
2. **Cleanup:** delete the untracked `.pi/` folder in the worktree (`/usr/bin/rm -rf <worktree>/.pi`) before gates.

Re-record the same three gates with `closeout.py gate`, add a short Round 2 section to `builds/sk-8uy/report.md` and send the path.

## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-8uy` in the main checkout. The live example is sk-xr6 and its question sk-q-b66d22c3ccbea7ea (filed by hand after the owner asked "what happened with our OFS work, I don't see it anywhere").
- `skills/tight-spec/SKILL.md` (sizing, the no-tickets-before-approval rule, the interview, and "5. Gate and hand off", which sk-81o already changed to file owner-only actions as steps).
- `skills/to-tickets/SKILL.md` (start gate, hand back) and `skills/tickets/SKILL.md` (Owner asks: `ask.py question` and `ask.py step`; Docket approval parts for `docket new --body`).
- `skills/dispatch/chat.md` **Write by source** (owner chat files questions first raised in its conversation).
- `writing-for-agents`.


## Tickets
sk-8uy. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
This is skill text only, so use `writing-for-agents` with live Pi sessions: `pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`, run through `hc run --bg --label ticket=sk-8uy --label scratch=1`, at most five at a time, each stopped with `hc kill` afterwards.

Scenario: an agent in a docket repo sizes a request as project-size and has two open interview questions, one of which the owner may answer later from docket.
- Before (current text): record what it files. Expect nothing in docket.
- After: 5/5 open one decision ticket with a complete body and file the open question with `ask.py question` on it, and no build tickets.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against bd8ac7de06cb5e7fa96454b8dd5827bc1f189f74: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The spec ticket is `docket new --type decision`, filed in the main checkout with the standard body parts. Its title starts with "Spec:". This is not a build ticket, and the no-build-tickets-before-approval rule stays.
- Questions use `ask.py question <spec ticket>` (one ask per record). Owner-only steps use `ask.py step` (sk-81o's wording). Questions answered live in chat need no record.
- On approval, `to-tickets` links the build tickets to the spec ticket (`--related` or parent, whichever `to-tickets` already uses), and the spec ticket closes with the approval.
- Small-change specs: no ticket until approval, as today.


## Scope and boundaries
Allowed: `skills/tight-spec/SKILL.md`, `skills/to-tickets/SKILL.md` (start gate and hand back only), `skills/tickets/SKILL.md` (one line if needed). Keep `tight-spec`'s always-on description under budget (`scripts/check.py`). Off limits: `design-pack` and `statechart` (sk-d8o), dispatch scripts, docket. Siblings running: sk-z5v, sk-flt, sk-vat, sk-j54 (all dispatch scripts and dispatch docs), so there should be no overlap.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-8uy devserve up`; otherwise use the launch owner spec-ticket. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-8uy/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Live sessions show 0/5 → 5/5 (or say why not). The report lists the session addresses and that they were stopped.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-8uy --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/spec-ticket. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
