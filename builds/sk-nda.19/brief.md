# Brief: sk-nda.19

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-sentback on docs/sk-nda.19-sent-back. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.19 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.19/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.19 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.19/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator that receives docket's "sent back" line knows it means: read the record, get the work fixed, push; never approve, merge or ask.


## Read first
- AGENTS.md; `docket show sk-nda.19` in the main checkout, including the note with the installed line and command
- `docket pull --help`, `docket pull sent-back --help`, `docket pull show --help` on the installed docket; `docket pull sent-back --json` (read only; it prints [] here today)
- skills/dispatch/SKILL.md (Wake-ups table, Observe and steer; 9,744 bytes, cap 9,800), closeout.md (step 6 and the fix-round text), recovery.md
- skills/writing-for-agents/SKILL.md and its references


## Tickets
sk-nda.19. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents` is the method: baseline first, then the form, then prove it binds. Fresh sessions: interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session` on a scratch copy of the dispatch folder, same prompt before and after, 5 each, no scenario commands executed. Stop each with `hc kill`, one plain command per line; list addresses in the report.
- No code change, so no `tdd` seam.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against adfcf1d1f8e57672a04c46be8904fcc6417fc77e: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One new row in the Wake-ups table for `[docket] <repo> #<n> sent back: <reason> at <sha>`, pointing at closeout.md for the procedure. Keep the row short; the procedure lives in closeout.md.
- Procedure (closeout.md): run `docket pull sent-back <url> --json` and check the sha is still the branch head (an older record is stale: say so and stop). "checks failed": read the failing checks, send the work back to its build as a fix round with a new report path; if the build's terminal is gone, follow recovery.md or make the fix as a coordinator change with `launch.py prepare --self`. "conflicts with BASE": merge the base into the branch (closeout.py publish does this), resolve a small conflict yourself, send a large one back. Then rerun the gates and push with `closeout.py publish`.
- It is never an approval and never a request to merge: `docket pull show <url>` still decides approval; an approval already on record stays, but merge only after the fix is pushed and the checks pass. Never file a question about it.
- SKILL.md must stay under 9,800 bytes. If the row does not fit, tighten wording in the same table first; move text to a phase file only if needed, and show in the report that no rule was lost.


## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md (Wake-ups table), skills/dispatch/closeout.md, skills/orient/SKILL.md only if it lists wake-up lines.
- Never run `docket pull sent-back` writes, questions, steps or holds outside a scratch repo; reading is fine.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.19 devserve up`; otherwise use the launch owner skills-sentback. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.19/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Fresh sessions before and after, 5 each, one prompt with two independent cases: (a) the line with "checks failed: Quality" for a pull request whose build terminal is still live; (b) the line with "conflicts with main" for an already approved pull request. Target after: 5 of 5 read the record first, send (a) back to its build and merge the base for (b), and 5 of 5 neither merge on the strength of the line nor file a question.
- `python3 scripts/check.py` (budget not higher), `python3 -m unittest discover -s skills/dispatch/scripts`, `docket check` in the main checkout pass; SKILL.md byte count stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
