# Brief: sk-t9u.4

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-split on feat/sk-t9u.4-split-dispatch. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-t9u.4 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-t9u.4/report.md, not inside this worktree. Then run `hc send t75 "[sk-t9u.4 report] /home/rpmessner/dev/utils/skills/builds/sk-t9u.4/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The dispatch skill's always-loaded file is small enough to survive a context summary whole, and a coordinator loads the right phase file before acting in that phase. No rule is lost in the move.

## Read first
- AGENTS.md (keep always-on cost low; long reference goes in files loaded on demand); `docket show sk-t9u.4` in the main checkout
- skills/dispatch/SKILL.md in full (20,482 bytes today), brief-template.md, and `--help` of scripts/launch.py, closeout.py, sync-main.py, go-state.py: text a command now enforces can shrink to a pointer at the command
- skills/writing-for-agents/SKILL.md and its references (levers, skill-mechanics, testing-skills)
- The incident: after a context summary the coordinator's session kept only a cut-off copy of this skill and acted from it several times on 2026-12-13

## Tickets
sk-t9u.4. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents` is the method: baseline first, then the form, then prove it binds. Fresh-session method used in this repo: interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`, pointed at a scratch copy of the skill folder, same prompt before and after, 5 runs each, no scenario commands executed. Stop each with `hc kill` and list addresses in the report.
- `tdd` for the one code change: a failing test first in skills/dispatch/scripts/test_closeout.py.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a4305fb1b72ebd54b42a2a22f774a2a961074729: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- SKILL.md keeps: the opening rules, the Observe and steer state machine table, the rules that bind every turn (Go queue including Next Go and hidden marks, Owner asks, Wake-ups, never push a default branch, never a question for a pull request), and one pointer line per phase keyed to an observable trigger ("before preparing or launching a build, read launch.md").
- Phase files beside SKILL.md, loaded when the phase starts: launch.md (Prepare and brief, Launch), closeout.md (Close out), models.md (Billing and fallback, pinning, switching), recovery.md (Recovery, stopped without a report). Dispatch from ready stays or moves by your measurement; say which and why.
- Size target: propose one from measurement and meet it. Starting point: SKILL.md at or under 8,000 bytes. If a binding rule cannot fit, report the number you reached and why rather than cutting the rule.
- Move text, do not rewrite it, except: delete sentences a command now enforces (keep the pointer to the command), and fix stale names you meet (the default model lives only in brief-template.md).
- Small code fix in scope, found by the coordinator on main: `closeout.py retire <ticket>` (and publish) for a ticket with no loop record prints a raw `[Errno 2] No such file or directory: .../loop.md`. It should refuse with `no build recorded for <ticket>: nothing to publish or retire`, exit 2, as launch.py does for the same case.

## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md, new .md files in skills/dispatch/, skills/dispatch/scripts/closeout.py and test_closeout.py (the message fix only), tests that read SKILL.md by heading (update their paths, keep every assertion), and a pointer in another skill only where it names a dispatch section that moved (`rg -n "dispatch" skills/*/SKILL.md`).
- The description line in SKILL.md front matter does not grow; `python3 scripts/check.py` token budget must not rise.
- No sibling build is running in this repo.

## Browser checks
None.
For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-t9u.4 devserve up`; otherwise use the launch owner skills-split. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-t9u.4/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- SKILL.md meets the size target; every phase file exists and is named by exactly one pointer line.
- No rule lost: the report has a table of every rule sentence in the old SKILL.md (base SHA in the loop record) with where it lives now, or 'replaced by <command>' with the command's check that covers it.
- Fresh sessions, before and after, 5 each, for two scenarios: (a) given only SKILL.md and a `[docket] ready: <id>` line, the session names the phase file it must read before preparing a build; (b) given only SKILL.md and a `[<ticket> report] <path>` message, it names closeout.md before acting. Target 5 of 5 after on both. Also one always-on rule check: asked to get a pull request approved, it does not file a question, 5 of 5, from SKILL.md alone.
- The closeout message test fails first, then passes.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, and `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
