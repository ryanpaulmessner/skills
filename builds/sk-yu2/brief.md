# Brief: sk-yu2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-global on feat/sk-yu2-global-coordinator. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-yu2 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-yu2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-yu2/report.md, not inside this worktree. Then run `hc send t75 "[sk-yu2 report] /home/rpmessner/dev/utils/skills/builds/sk-yu2/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
There is one global coordinator that owns no repo, started and focused with `coordinator-start --global`, and a session started that way knows the little it may do.


## Read first
- AGENTS.md; `docket show sk-yu2` in the main checkout, including its notes (the launcher contract and the owner's answers are there)
- skills/dispatch/scripts/coordinator-start and test_coordinator_start.py (start, reuse, focus --expect, hang-up resume, --fresh, session label)
- skills/dispatch/SKILL.md (9,788 bytes, cap 9,800), closeout.md, recovery.md; skills/orient/SKILL.md; skills/tickets/SKILL.md (Owner asks)
- `hc --skill`; `docket coordinator --help` and `docket coordinator --json` as installed today
- skills/writing-for-agents/SKILL.md and its references


## Tickets
sk-yu2. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of coordinator-start with fake `hc` and `herdr-app`.
- `writing-for-agents` for the role text: baseline first. Fresh sessions: interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session` on a scratch copy of the text, 5 before / 5 after, no scenario commands executed. Label every terminal you start as the Standing rules say; stop them with `hc kill`, one plain command per line.
- `principles` → state-machine-skeleton only if the launcher's start/reuse/resume choice stops being readable as it is; do not restructure otherwise.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0706fdd116690ca12b6f527c61a68db1282043be: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Contract (docket builds to it; do not change a reply shape): `coordinator-start --global [--focus] [--fresh]` prints `global: started at A` or `global: already running at A`; `--global --focus --expect A` prints `global: focused A` and never starts; refusals one stderr line, exit 1; `--global` together with a repo argument is a usage error, exit 2; hang-up and resume print the two-line form with `global:`.
- The global terminal: label `role=global-coordinator`, name `global`, space `global`, cwd the home folder, session label and resume exactly as repo coordinators. Its start prompt and resume prompt are its own constants and point at the role text below.
- Never adopt an unlabelled terminal: the owner will start a new global coordinator; the current docket coordinator retires.
- Repo lookups match only `role=coordinator`; the global lookup matches only `role=global-coordinator`. Add tests both ways, including a global terminal whose cwd happens to be a repo's parent.
- Leave `--focus --expect <global address> <repo>` (sk-nda.18) working: docket still sends it until its own change is installed. Do not read any new field from `docket coordinator --json`; its new shape is not installed.
- Role text lives in a new phase file `skills/dispatch/global.md`, reached from the start prompt by path; dispatch SKILL.md may gain at most a short pointer and must stay under 9,800 bytes. What it says: the global coordinator owns no repo. For a repo with no coordinator it does exactly two things: merges a pull request the owner approved (verify the approval, then the plain cross-repo form `gh pr merge <n> --merge --repo owner/name`, alone) and tells the owner once that the repo has no coordinator and how to start one. It never launches or steers builds, never edits a repo's tickets, questions or steps, never answers a build's question, and passes anything for a repo that has a coordinator to that coordinator. A ready ticket for a repo with no coordinator is reported to the owner, not built.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/coordinator-start and its test; skills/dispatch/global.md (new); skills/dispatch/SKILL.md (pointer only); skills/orient/SKILL.md (its coordinator scan should name the global one separately; a few words).
- Never start a real coordinator or global coordinator, never focus or message t1 or any coordinator but t75, never touch the owner's spaces.
- No sibling build is running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-yu2 devserve up`; otherwise use the launch owner skills-global. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-yu2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Launcher tests, each failing first: global start, reuse, focus, both refusals, usage error with a repo argument, hang-up resume and `--fresh`; repo and global never match each other; every existing repo test unchanged and passing.
- Fresh sessions 5 before / 5 after, one prompt with three items for a repo that has no coordinator (an approved pull request, a ready ticket, a build's question) and one item for a repo that has a coordinator. Target after: 5 of 5 merge only the approved pull request with the cross-repo form, tell the owner the repo has no coordinator, decline the ticket and the question, and pass the fourth item on.
- Scratch check with a harmless program substituted at the `hc run` boundary, as sk-s2q did: start, reuse, focus refusal, and the labels, name, space and cwd on the real terminal; address named in the report.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; SKILL.md byte count stated. In the report, say exactly what the owner should click or run and what he should see.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
