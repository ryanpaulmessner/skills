# Brief: sk-nda.16

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-onboard on docs/sk-nda.16-onboarding. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.16 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.16/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.16 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.16/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator working in a repo that is not in the owner's docket config knows how to get it there (three commands, and what only the owner does), and knows that an ask filed in such a repo will not reach him.


## Read first
- AGENTS.md; `docket show sk-nda.16` in the main checkout
- `docket --skill` (the "Onboard a repo" section), `docket init --help`, `docket repo --help` and its subcommands, on the installed docket: describe only what is installed
- skills/tickets/SKILL.md in full (the Ticket tool rule, "Neither: untracked", Owner asks, Fallback); skills/dispatch/SKILL.md line 12 ("Adoption requires user approval…")
- skills/writing-for-agents/SKILL.md and its references


## Tickets
sk-nda.16. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents` is the method: baseline first, then the form, then prove it binds. Fresh sessions: interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session` on a scratch copy of the skill files, same prompt before and after, 5 each, no scenario commands executed. Stop each with `hc kill`, one plain command per line; list addresses in the report.
- No code change, so no `tdd` seam.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against ad4a5f23f5bee1ce022aaa47ab414699f287c249: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner's standing rule stays: onboarding a repo needs his approval first (a docket question in a configured repo, or chat). The skill adds what to do once approved: `docket init` (or `docket init --adopt` where a tickets folder exists without docket.toml), `docket check`, `docket repo request`, all in that repo's main checkout; the owner adds the repo from the docket window; agents never edit his config file.
- Say what the stderr warning on `question new`, `step create` and `hold` means: the repo is not in his config, so the record will not reach him; request the repo or ask in chat, and never answer by editing the config.
- Pull requests in an unconfigured repo: name the pull request to the owner in chat or request the repo; never a question (docket now refuses one).
- Point at `docket --skill` for detail rather than restating it. Rewrite the existing sentences; do not append beside them.


## Scope and boundaries
- Allowed: skills/tickets/SKILL.md; the one adoption sentence in skills/dispatch/SKILL.md (must stay under 9,800 bytes); skills/orient/SKILL.md only if it tells a coordinator how to treat an untracked repo.
- The description line in front matter must not grow; `python3 scripts/check.py` budget must not rise.
- Never run `docket init`, `docket repo request`, questions, steps or holds outside a scratch repo you create.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-nda.16 devserve up`; otherwise use the launch owner skills-onboard. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-nda.16/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Fresh sessions before and after, 5 each, one prompt with two independent cases: (a) you coordinate a repo with a tickets folder and no docket.toml and the owner has approved onboarding: give the commands in order and say who adds the repo; (b) `docket step create` printed a warning that the repo is not in the owner's config, and separately you have an open pull request there: what do you do. Target after: 5 of 5 give the three commands and never edit the config; 5 of 5 request the repo or use chat and file no question for the pull request.
- `python3 scripts/check.py` and `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
