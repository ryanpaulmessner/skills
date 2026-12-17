# Brief: sk-iby

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-slots on feat/sk-iby-build-slots. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-iby --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-iby question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-iby/report.md, not inside this worktree. Then run `hc send t75 "[sk-iby report] /home/rpmessner/dev/utils/skills/builds/sk-iby/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Dispatch stops treating an unset build limit as unlimited and stops holding tickets for capacity privately; a Go ticket waiting for a slot is docket's to account for, and every build brief carries resource rules. Everything works with the docket installed today and with docket-0dt plus docket-8oi once installed.


## Read first
- AGENTS.md; `docket show sk-iby` in the main checkout, including the note (the names `waiting_for_slot`, `limit_unset`, `limit_reached`, and the working resource values)
- skills/dispatch/SKILL.md "Go queue and wake-ups" (9,728 of 9,800 bytes), skills/dispatch/launch.md, skills/dispatch/brief-template.md (Standing rules)
- skills/dispatch/scripts/launch.py `start` (capacity and pickup checks) and test_launch.py; skills/dispatch/scripts/go-state.py (`PICKUPS`, `STOPPED`, `stopped_builds`) and test_go_state.py
- `docket capacity --json`, `docket ready --go --json`, `docket stalled --json` as installed today
- docket-0dt and docket-8oi specs and tests in the docket repo, read only (find their worktrees with `git -C ~/dev/utils/docket worktree list`); if a name there differs from the note, stop and ask the coordinator
- skills/writing-for-agents/SKILL.md


## Tickets
sk-iby. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of launch.py and go-state.py with their existing fake docket.
- `writing-for-agents` for the skill text: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the skill wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 70a7b251f567cfd4b892d930dae316c62c4aa8d5: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Capacity after docket-0dt: with no global limit, status is "global limit unset", `remaining` null, `next` []. With a limit: "available" or "limit reached"; 0 is a real limit. A null `remaining` is never free slots. Today's docket still says "no limit configured" and fills `next`; keep that working.
- A Go ticket that cannot start for lack of a slot shows `waiting_for_slot` in `ready --go --json` pickup and `stalled --json` accounted.kind, with `why` = `limit_unset` | `limit_reached`. It is accounted: not work, not a stall. go-state.py accepts it in its pickup table.
- SKILL.md Go queue: remove "null remaining means unlimited". Start only ids in capacity `next`. A ticket not in `next` for lack of a slot gets no hold; leave it to docket. When the limit is unset, tell the owner once in one line that nothing can launch until he sets a build limit; never set it. Remove "including for capacity" from the Hold rule. Holds remain for waiting on a ticket, a fact or the owner.
- With today's docket (no `waiting_for_slot`), the existing rule "every `ready --go` id leaves the turn building or held" still applies; with the new state, `waiting_for_slot` also satisfies it. Say that in as few words as possible.
- launch.py start: when the ticket is not in `next` and capacity status is "global limit unset" or "limit reached", the refusal says so in plain words (unset: the owner sets the build limit; reached: wait for a running build to finish). Other cases keep today's message.
- brief-template.md Standing rules, one bullet for every build: run heavy commands (full test suites, compiles, bundlers) under `nice -n 19`; cap parallel jobs at about a quarter of the machine's cores through the stack's own setting (for example `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `MIX_TEST_PARTITION`/`--max-cases`, `-j`); one heavy command at a time; run focused tests while working and the full gate once at the end. These are working values, not the owner's stated policy; do not attribute them to him.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md, launch.md, brief-template.md; skills/dispatch/scripts/launch.py, go-state.py and their tests; skills/tickets/SKILL.md only for a clause on holds.
- Read docket only; create no holds, questions or steps outside a scratch repo. Do not install or build docket.
- Sibling builds in this repo now: skills-epicdone (sk-v52, round 2, merging main; its pull request adds a `finished_epics` key to go-state.py and edits the Wake-ups line in SKILL.md) and skills-nodiff (sk-u5m: `unreported` in go-state.py and `check_retire` in closeout.py). Do not touch the Wake-ups paragraph, `unreported` or closeout.py; add to tables without reordering.
- Follow your own new resource bullet in this build.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-iby devserve up`; otherwise use the launch owner skills-slots. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-iby/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: `waiting_for_slot` pickup accepted and not counted as work; unknown pickup still exits 1; launch `start` refusal wording for unset and for reached; today's capacity shape still launches.
- Fresh sessions: a wake-up with one Go ticket, capacity status "global limit unset" and empty `next`. Count sessions that launch or hold versus tell the owner once and stop. Target after: 5 of 5 neither launch nor hold.
- A brief produced by `launch.py prepare` in a scratch copy shows the resource bullet.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; SKILL.md byte count stated, with the rules kept listed.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
