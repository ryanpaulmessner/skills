# Brief: sk-fol.3 — delete the old dispatch transport

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/sk-cleanup on feat/sk-fol.3-delete-old-scripts. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits on this branch are authorized; the commit hooks must pass, never use --no-verify. The coordinator owns publication.
- Use foreman only for offline ticket and document verbs. Never run its service verbs or start its units.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a safety hook refuses a command, do not work around it: report it to the coordinator. Tracked files are deleted with `git rm` (without --force); untracked files you created with `/usr/bin/rm`.
- A question for Ryan goes to the coordinator: `hc send t1 "[sk-fol.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-fol.3/report.md, not inside this worktree. Then run `hc send t1 "[sk-fol.3 report] /home/rpmessner/dev/utils/skills/builds/sk-fol.3/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Nothing in the skills repo launches, waits on or steers builds through tmux or the foreman board any more: the old scripts, the pi `foreman-wait` extension and the session-launch templates are gone, and no skill names a foreman service verb as a command.

## Read first
The worktree's AGENTS.md and CLAUDE.md; `writing-for-agents`; /home/rpmessner/dev/dotfiles/docs/specs/herdr-workspace.md decision 20; the ticket and its note; skills/dispatch/SKILL.md and skills/orient/SKILL.md as rewritten (they are the new truth); catalog.toml.

## Tickets
sk-fol.3. Read it with `foreman show sk-fol.3`. Do not edit ticket files in this worktree; the coordinator has marked it in progress and closes it after verification. Report discovered work rather than creating tickets.

## Skills
- `tdd`: keep the existing tests of the scripts that stay (ready-repos, preview-cleanup, try-it brief) green; delete tests of deleted scripts. For the preview-cleanup change below, write the failing test first.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 6da67649051cebd365b555af97431ee08c1f0206: Standards then Spec (the ticket). Run the axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Stay: `ready-repos.py`, `preview-cleanup.py`, the try-it brief test, and the offline foreman ticket and document verbs (new, show, ls, ready, update, note, close, reopen, dep, tree, check, doc path, adopt).
- Go: `pi-pane`, `pi-wait`, `pi-window`, `scratch-pane-check.py` and their tests, the board sender script, `pi/foreman-wait`, the session-launch templates, and 'Board parked' banners made obsolete by the rewrites.
- `preview-cleanup.py --list-stale` still calls `foreman show --overlay` (a board read). Replace it with the offline rule `orient` now uses: ticket closed = stale, open or in progress = retain, unreadable = unknown.
- Skills that tell agents to send board events (for example an `epic spec` or `start_spec` event, `ask`, `wait`, `card-reply`) lose that instruction. Where a skill sent a question or approval through the board, it now asks in chat, or names the interim Herdr questions view, as `dispatch` does. Do not invent a replacement mechanism beyond that. If removing an instruction would change what a skill decides (not just how it reports), stop and ask.
- The pi extension folder is linked into pi's config on this machine: deleting it from the repo is the ticket; do not edit /home/rpmessner/.pi. Note in the report that the dangling link needs removing.
- The always-on budget is nearly full (2477 of 2500 tokens): this ticket should lower it, never raise it.

## Scope and boundaries
The skills repo only. Do not run or start anything from the scripts you delete. Do not touch pi/house-guard. Read-only checks of systemd unit state are allowed (`systemctl --user is-enabled ...`); change no unit.

## Browser checks
None: this work has no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
Every acceptance box on the ticket holds, with the search commands and their output in the report; `python3 scripts/check.py` reports 0 errors; `node pi/house-guard/test.ts` passes; the remaining script tests pass.

## Report back
At the standing-rules report path: what changed, evidence for each acceptance line, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Say plainly what you could not verify. Then send the report path as specified above.
