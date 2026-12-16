# Brief: sk-oa3

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-plugindialog on fix/sk-oa3-plugin-dialog. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-oa3 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-oa3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-oa3/report.md, not inside this worktree. Then run `hc send t75 "[sk-oa3 report] /home/rpmessner/dev/utils/skills/builds/sk-oa3/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Installing a Claude Code plugin while sessions are open no longer leaves coordinators blocked on a "Turn on the plugin …? It was installed while this session was open" dialog: the cause is known with evidence, and the smallest fix is in place or handed to the repo that owns it.


## Read first
- AGENTS.md; `docket show sk-oa3` in the main checkout, including the owner's note (the gw2, we_go_next_dev and form-engine coordinators stay on the dialog on purpose; never touch them)
- Claude Code documentation for plugins and settings (the docs map at https://code.claude.com/docs/en/claude_code_docs_map.md; plugin, settings and marketplace pages), and `claude plugin --help`, `claude --help`
- ~/.claude/settings.json and ~/.claude/plugins/ (read only) to see how rust-analyzer-lsp@claude-plugins-official is recorded
- The skills that install tools or plugins: search skills/ for `plugin` and `claude plugin`


## Tickets
sk-oa3. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: none; this is a cause finding plus a text or settings change. Use `diagnosing-bugs` for the cause and `research` for the documentation reading.
- `writing-for-agents` if the fix is a skill line.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 88af1fb7966c221837c4541ff8b7aa72f90d1299: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Find the cause first: which install path or setting produces the mid-session dialog, and whether any documented setting, flag or scope (user, project, local) suppresses it or defers it to the next start.
- Hard safety rule: never install, enable, disable, update or remove a plugin, and never change settings, in the real ~/.claude or in any project's .claude folder. Doing so can put the same dialog on every open session on this machine. Any live probe runs with an isolated configuration folder (`CLAUDE_CONFIG_DIR` pointing into your scratch folder) and a scratch project. If the probe needs a login in that isolated folder, do not copy credentials: send a question to the coordinator saying exactly what the owner would have to do, and continue with the documentation evidence meanwhile.
- Never send keys or text to a terminal you did not start; never `hc send --force`.
- If the fix is a setting in the Claude configuration that dotfiles manages, do not edit it: write the exact setting, file and evidence in the report for the dotfiles coordinator. If the fix is a rule (for example: install plugins only with no sessions open, or from a named scope), put one line in the skill that installs them, or say there is no such skill and name where the line belongs.
- Say in the report whether go-state.py or orient should list coordinators blocked on a dialog (docket already reports them `unreachable`); recommend, do not build it.


## Scope and boundaries
- Allowed: a write-up at builds/sk-oa3/ via the report; at most one line in one skill under skills/ if a rule is the fix. No script changes.
- Off limits: ~/.claude, ~/.config, ~/dev/dotfiles, other repos, the three parked coordinators (t1cb, t1bn, t8r) and every terminal you did not start.
- Sibling builds running now in this repo (skills-keepask, skills-pickups, skills-epicdone) edit skills/dispatch; stay out of that folder.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-oa3 devserve up`; otherwise use the launch owner skills-plugindialog. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-oa3/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- The report states the cause with evidence (documentation quotes with links, and an isolated-folder probe if one was possible; say plainly if no probe ran and why).
- The report lists the available settings or flags and which one, if any, prevents the dialog; or states with evidence that none exists.
- The chosen fix is either in this branch (a skill line) or written as an exact hand-off for dotfiles, and anything not verified live is named as not verified.
- `python3 scripts/check.py` and `docket check` in the main checkout pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
