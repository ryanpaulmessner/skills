# Brief: sk-rep

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/rolesplit on docs/sk-rep-role-split. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-rep`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-rep --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-rep question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-rep/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-rep images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-rep/report.md, not inside this worktree. Then run `hc send t75 "[sk-rep report] ~/dev/utils/skills/builds/sk-rep/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A design proposal the owner can choose from: whether and how one coordinator session splits into (1) a coordinator loop with no owner chat and (2) an owner-facing session, written to `builds/sk-rep/plan.md` (path from `docket doc path plan sk-rep` in the main checkout). No skill, script or hook changes.


## Read first
- AGENTS.md here and `~/dev/AGENTS.md` ("Herdr runs, docket records"); `docket show sk-rep` in the main checkout
- skills/dispatch/SKILL.md, skills/dispatch/brief-template.md, skills/dispatch/scripts/ (launch.py, closeout.py, go-state.py, coordinator-start: what each already does without an agent)
- skills/orient/SKILL.md, skills/tickets/SKILL.md (questions, steps, holds, go marks, capacity)
- `~/.claude/hooks/stalled-go.py`, `recorded-asks.py`, `coordinator.py`, `merge-approval.py`, `docket-owner.py` (read only): which checks assume one session is both roles
- Read only, in docket's main checkout: the ticket file for docket-y88 (the owner's inbox) under `~/dev/utils/docket*/tickets/`, and its question docket-q-89c27a7be9404517 if the file is readable. Never run or edit anything there.
- `hc --skill` for role and space labels (`role=coordinator`)
- skills/principles (state-machine-skeleton) and skills/design-pack


## Tickets
sk-rep. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- No tdd: no code changes.
- `design-pack` for the state and flow views; `principles` → state-machine-skeleton for the ownership table; `writing-for-people` for the document.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 408db5840077fcb735f4d3eabf02a51c5c7def43: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner asked on 2026-12-15: "i'm wondering if we should separate out the roles of the 'coordinator' with the session the owner communicates with?" The docket coordinator recommends yes. The proposal still presents the choice honestly: at least "split as two sessions", "keep one session, move close-out into scripts so chat is no longer blocked", and "no change", each with cost and what it leaves unsolved, and one recommendation.
- Fixed constraints, not open for redesign: the owner's asks are docket records (one ask = one record: a question, a step, or an open pull request); agents never set go marks, answer questions, change limits or approve pulls; approvals happen on docket's Pull requests screen and cover one commit; rules live in skills, AGENTS.md and hooks, never in a vendor's memory folder; builds are pi sessions and never push; nothing here may depend on Claude Code only (pi coordinators must be possible).
- The proposal must settle, each with a decision and a reason:
  1. Single writer per action: a table of every action (file ticket, note, question, step, hold, release, launch, send to a build, close-out review, publish, merge, retire, close ticket, records pull request, lesson ticket) with exactly one owning role, and what the other role does when it wants that action (which record it writes).
  2. How the owner's spoken instructions reach the coordinator: as tickets and notes the coordinator reads on its wake-ups, not relayed chat. Say what wakes the coordinator and what happens to an urgent instruction ("stop that build").
  3. Which Stop hook applies to which role, and how a hook tells the roles apart (Herdr label, environment variable or other); what the owner-facing session's own stop condition is.
  4. How much of close-out moves from the agent into scripts: combined gates before publish, merge after Approve, install. Name what stays judgement (review, briefs, conflict resolution).
  5. Naming and discovery in Herdr (role labels, one pair per repo or one owner-facing session for all repos) and what orient reports for each role.
  6. Fit with docket-y88 so the two designs do not overlap: what the inbox shows versus what the owner-facing session says.
- Include one worked day traced through both roles: an owner instruction, a build question, a build report, a pull request, an Approve, a merge, a correction from the owner.
- End with the follow-up tickets the recommended option needs, as a list of titles with one line each. Do not file them.


## Scope and boundaries
- Allowed: `builds/sk-rep/plan.md` in the main checkout's builds folder as the doc path prints it, plus your report. Nothing under skills/, scripts/, pi/ or any hook.
- Create no docket records. Start no sessions.
- Plain words, short sentences; the reader is the owner, on a phone-width screen as often as not. Tables for the ownership matrix and the options.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-rep devserve up`; otherwise use the launch owner rolesplit. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-rep/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- `builds/sk-rep/plan.md` has: the options with a recommendation; the six decisions; the single-writer table with no action owned by two roles or by none; the worked day; the follow-up ticket list; open questions only the owner can answer, each phrased as a choice with a recommendation.
- Every claim about what a script or hook does today cites its file and line.
- `python3 scripts/check.py` passes (nothing tracked outside builds/ changed).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
