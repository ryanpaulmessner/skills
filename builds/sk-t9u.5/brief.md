# Brief: sk-t9u.5

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-emptyboard on feat/sk-t9u.5-empty-board. One writer per worktree. Start no child agents except the fresh test sessions this brief authorizes under Skills.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question new`, `docket hold`, `docket release` or `docket go` on this repo: use a scratch docket repo for any probe.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop any test session of yours with `hc kill`, one plain command per line, and list addresses in the report.
- If a guard refuses a command, do not route around it in any form; report the exact command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-t9u.5 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-t9u.5/report.md, not inside this worktree. Then run `hc send t75 "[sk-t9u.5 report] /home/rpmessner/dev/utils/skills/builds/sk-t9u.5/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator whose board has nothing buildable does not just report that it is waiting: its wake-up read names the state, and the skill tells it to turn its own friction and the day's open report lines into tickets and recommend what to approve next.

## Read first
- AGENTS.md; `docket show sk-t9u.5` in /home/rpmessner/dev/utils/skills (the incident and the proposal block)
- skills/dispatch/SKILL.md "Dispatch from ready" (Go queue, Owner asks, Marks the queue hides, Wake-ups); skills/orient/SKILL.md Frontier and Answer; skills/dispatch/scripts/go-state.py and test_go_state.py
- skills/writing-for-agents/SKILL.md and references/testing-skills.md; skills/lessons/SKILL.md

## Tickets
sk-t9u.5. Start with `docket update sk-t9u.5 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: tests first, at the script's command-line seam, with real git in temporary repos and fake `hc`/`docket`/`gh` on PATH, as skills/dispatch/scripts/test_coordinator_start.py and test_go_state.py do.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 9a33fcf3f44a0cd567e3c0d84ff65de962808dd4: Standards, Spec, and Risk (a script that deletes or moves files in the main checkout must fail safe). Run axes in this session. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for the skill text: say the command, not the steps it replaces.
- Fresh-session check for the text (same method as /home/rpmessner/dev/utils/skills/builds/sk-nda.6/report.md: interactive `hc run --bg` pi on openai-codex/gpt-6.3-astra with `--tools read --no-mcp --no-skills --no-context-files --no-session`, text by absolute path in a scratch folder, nothing executed; these sessions are authorized). Scenario: a wake-up line for a merged pull request arrives; every approved ticket is held or waiting on the owner; no other open ticket exists; today's reports contain two 'Not verified' lines and the coordinator typed the same eight-step close-out by hand all day. Ask for this turn's literal commands and final message. Pass = at least one `docket new` for friction or an open report line, and a final message that recommends which to approve first. 5 sessions on current text, 5 on yours; after must be 5 of 5.

## Decisions already made
- go-state.py gains a `board` field in its JSON: `empty` when no open, non-epic, non-deferred ticket is buildable without the owner (every approved one is building, held or waiting on the owner per `pickup`, and there is no unapproved ready ticket), else `work`. Exit codes stay as they are for hidden marks; add exit 4 for `empty` only when there are no hidden marks (document the precedence in the docstring). Unknown reads still exit 1.
- An unapproved ready ticket is not an empty board: the action there is to recommend it for Go, which the same sentence covers.
- Skill text, once, in dispatch Go queue; the Wake-ups table and orient's Next point to it: when the board is empty, file as tickets (a) steps you repeated by hand, (b) 'Not verified' and remaining-work lines from reports closed since the last such sweep, (c) anything a guard or tool refused that looked legitimate; then tell the owner in one line each which you recommend approving first. Filing needs no Go; launching does. Do not file duplicates: search open tickets first. Do not invent work to look busy: no friction and no open lines means say so once and stop.
- Decisions about what to take stay tickets, per this repo's AGENTS.md.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py and its test, skills/dispatch/SKILL.md (one sentence in Go queue, one table cell), skills/orient/SKILL.md (one sentence).
- Sibling builds running now, all touching skills/dispatch/: skills-syncmain (sk-t9u.1: scripts/sync-main.py, Close out text), skills-launch (sk-t9u.2: scripts/launch.py, Prepare/Launch text), skills-emptyboard (sk-t9u.5: scripts/go-state.py, Go queue text). Keep your SKILL.md edits to the sentences your ticket names; the coordinator resolves overlap at close-out.

## Done when
- go-state tests for `empty`, `work`, precedence with hidden marks, and unknown; each seen failing first.
- Baseline and after counts with one quoted line per session; after is 5 of 5.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in /home/rpmessner/dev/utils/skills pass. Test sessions stopped and listed.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Include a `## Try it` block with the exact command the owner can run and what he should see. Then send the report path as specified above.
