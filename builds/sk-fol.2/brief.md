# Brief: sk-fol.2 — rewrite orient over hc

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/sk-orient on feat/sk-fol.2-orient-hc. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- Use foreman only for offline ticket and document verbs. Never run its service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator.
- A question for Ryan goes to the coordinator: `hc send t1 "[sk-fol.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-fol.2/report.md, not inside this worktree. Then run `hc send t1 "[sk-fol.2 report] /home/rpmessner/dev/utils/skills/builds/sk-fol.2/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The `orient` skill tells a coordinator starting a session what is live, from Herdr (`hc`, `herdr-app`), and keeps its ready-ticket, unpushed-branch and stale-preview reads; it no longer reads systemd units, the board or tmux.

## Read first
The worktree's AGENTS.md and CLAUDE.md; `writing-for-agents`; skills/orient/SKILL.md as it is; skills/dispatch/SKILL.md (just rewritten: labels, parent, recovery); /home/rpmessner/dev/dotfiles/docs/specs/herdr-workspace.md decision 21; the ticket and its note; `hc --skill`, `hc ls --help`, `hc get --help`, `herdr-app --skill`.

## Tickets
sk-fol.2. Read each with `foreman show <id>`. Do not edit ticket files in this worktree; the coordinator has marked them in progress and closes them after verification. Report discovered work rather than creating tickets.

## Skills
- `tdd`: none; a skill document. Check each command it names against the real tool.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 55d5614c39f98923ae88196a76d631093db496e6: Standards then Spec (the tickets above). Run the axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- `hc ls` JSON does not print labels; it filters with `--label`, and `hc get` shows them.
- Builds carry `ticket=<id>` and have the coordinator as parent; with the env wrapper the agent shows as `env` or null.
- The output shape is yours.
- Old scripts under skills/dispatch/scripts (pi-pane, pi-wait, pi-window) are deleted by a later ticket: do not reference them and do not delete them. `ready-repos.py` and `preview-cleanup.py` stay.

## Scope and boundaries
skills/orient/ only, plus the catalog entry if the description changes. Read-only `hc` and `herdr-app` commands only: launch nothing, send nothing except to t1. For the acceptance line 'run while a dispatched build is live', your own terminal and its sibling builds are live dispatched builds: follow the rewritten skill's reads by hand and paste what they return.

## Browser checks
None: this work has no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
Every acceptance box holds; `python3 scripts/check.py` reports 0 errors and stays within the always-on budget; `node pi/house-guard/test.ts` passes.

## Report back
At the standing-rules report path: what changed, evidence for each acceptance line, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Say plainly what you could not verify. Then send the report path as specified above.
