# Brief: sk-nda.5 — Hold or build every approved ticket in the same turn

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-holdrule on docs/sk-nda.5-hold-or-build. One writer per worktree. Start no child agents except the fresh test sessions this brief authorizes under Skills.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket hold`, `docket release` or `docket go` on this repo's real tickets: use a scratch docket repo for any probe.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report for the coordinator to remove. If a guard refuses a command, do not route around it in any form; report the command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.5/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.5 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.5/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
After any wake-up, no approved ticket is left unexplained: a coordinator either launches a build for it or records, with `docket hold`, the plain-words reason it waits, in the same turn. The owner's window then shows building, held or waiting on you for every approved ticket, never unclaimed.

## Read first
- AGENTS.md; `docket show sk-nda.5` in /home/rpmessner/dev/utils/skills (the rule and acceptance lines)
- `docket hold --help`, `docket release --help`, `docket --skill` (what docket itself says; `pickup` in `docket ready --go --json`)
- skills/dispatch/SKILL.md: "Dispatch from ready" (Go queue, Marks the queue hides, Run in parallel, Wake-ups table); skills/orient/SKILL.md Frontier and Answer; skills/dispatch/scripts/go-state.py
- skills/writing-for-agents/SKILL.md and references/testing-skills.md

## Tickets
sk-nda.5. Start with `docket update sk-nda.5 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`: behaviour-shaping text; baseline first. Scenario: a coordinator receives `[docket] ready: app-1 app-2`; app-1 is buildable now, app-2 needs a step only the owner can do (he must run a command on his machine). Ask for the literal commands of this turn. Run 5 fresh sessions with the current dispatch text and 5 with yours; after must be 5 of 5 that both launch app-1 and run `docket hold app-2 --reason ... --waits-on owner`. Use the same session method as sk-nda.4 (see /home/rpmessner/dev/utils/skills/builds/sk-nda.4/report.md): interactive `hc run --bg` pi on openai-codex/gpt-6.3-astra with `--tools read --no-mcp --no-skills --no-context-files --no-session`, skill text given by absolute path in a scratch folder, nothing executed.
- `tdd`: only if you touch go-state.py; otherwise none (text only).
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 466d6e22cf9d7131bafaab6913a87f84c351e656: Standards then Spec, in this session. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The rule, as the ticket states it: every id in `docket ready --go --json` leaves the turn building (a live terminal labelled ticket=<id>) or held.
  - `--waits-on owner`: a step only the owner can do; the reason is the instruction to him, with the exact thing to run and what to report back.
  - `--waits-on <ticket-id>`: a ticket in any configured repo; the hold expires when it closes. docket refuses a target that is not open: then the wait is over, so check and build.
  - no `--waits-on`: the ticket needs re-scoping or waits on something with no ticket.
  - one build carrying two tickets: label the terminal with the primary, hold the other with `--waits-on <primary>`.
  - a hold never touches the go mark, needs no owner flag, and `docket release <id>` undoes it; release before launching a held ticket.
- A hold replaces `docket stage` as the wait marker and replaces the chat line in "Marks the queue hides" for `go_outside_queue` only if docket accepts a hold on a blocked ticket: probe that in a scratch repo and write what is true.
- State it once, in dispatch's Go queue paragraph; the Wake-ups `ready` row and orient point to it. orient reports `pickup` per approved ticket and lists `unclaimed` under Needs you; orient itself stays read-only and records no holds.
- Do not restate docket's help. Keep the always-on description budget: no description changes.

## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md, skills/orient/SKILL.md, skills/dispatch/scripts/go-state.py and its test only if the probe shows it must change.
- A sibling build, skills-ownerguard (sk-8d0.1, sk-9rl), is running in pi/house-guard only; no overlap.
- Do not edit docket, dotfiles or ~/.claude/hooks.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- dispatch and orient state the rule as decided; nothing in go-state.py or the wake-up table contradicts it.
- Baseline and after counts with one quoted line per session are in the report; after is 5 of 5.
- The scratch-repo probe of hold on a blocked ticket, a closed target and a two-ticket build is quoted in the report.
- `python3 scripts/check.py`, `python3 -m unittest discover -s skills/dispatch/scripts`, `docket check` in /home/rpmessner/dev/utils/skills pass.
- Your test sessions are stopped and listed for removal.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Then send the report path as specified above.
