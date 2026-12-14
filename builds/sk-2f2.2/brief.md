# Brief: sk-2f2.2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-devsub on fix/sk-2f2.2-devserve-subfolder. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-2f2.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-2f2.2/report.md, not inside this worktree. Then run `hc send t75 "[sk-2f2.2 report] /home/rpmessner/dev/utils/skills/builds/sk-2f2.2/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`devserve up` run from a worktree's root starts the app registered at a subfolder of that repo, or refuses naming the folder to use; and when preview setup fails, the message says which step failed and shows its output without credentials.


## Read first
- AGENTS.md; `docket show sk-2f2.2` in the main checkout (the incident, from the We Go Next coordinator)
- skills/devserve/SKILL.md, configuration.md, lifecycle.md (the declared lifecycle; keep it true, regenerate with scripts/render_lifecycle.py if the states or effects change)
- skills/devserve/scripts/devserve (how the current folder is matched to a registered app; the setup path around the line printing "preview setup failed"), devserve_data.py, and the tests: test_devserve.py, test_integration.py, test_preview_rows.py
- ~/.config/devserve/apps.toml, read only: we_go_next is registered at a subfolder of its repo (path ~/dev/games/wow-addons/we_go_next_dev/we_go_next), gw2 at its repo root


## Tickets
sk-2f2.2. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam the existing tests use (a temporary config folder via DEVSERVE_CONFIG_DIR, temporary git repos and worktrees, the fake or tmux backend the suite already has). Never touch the installed config, real units or real databases.
- `diagnosing-bugs`: reproduce the incident first as a failing test: an app registered at <repo>/<sub>, `up` run from the root of a worktree of <repo>.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against f18a19e5de9fc7cbcf8412984f1686d87b772bc1: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Matching: the registered path's position inside its repo (path relative to the repo's top level) is the app's subpath. From any folder inside a worktree of that repo: if the current folder is inside the app's subpath, use it as today; if it is the worktree root or elsewhere and exactly one registered app lives in this repo, use <worktree>/<subpath> as the working directory; if several registered apps live in the repo and the folder is inside none, refuse and list their folders; if none match, refuse as today but name the registered paths.
- The preview's identity (unit name, database name, owner) must be the same whether `up` is run from the root or from the app folder, so `ls`, `down` and cleanup keep working. Show this in a test.
- Setup failure: name the step (create database, migrate, seed, start) and print that step's captured output with secrets removed: any value of DATABASE_URL, PG* password variables and anything from the env_file is replaced by `***`. Exit code unchanged.
- Brief template (skills/dispatch/brief-template.md, the browser-check line): say devserve finds the app folder from anywhere in the worktree; do not add a "run from the app folder" instruction that the fix makes unnecessary.


## Scope and boundaries
- Allowed: skills/devserve/scripts/ (devserve, devserve_data.py, tests), skills/devserve/*.md for what changed, skills/dispatch/brief-template.md (that one line) and skills/dispatch/scripts/test_try_it_brief.py only if it asserts on that line.
- Never run `devserve up` or `down` against the installed config, and never start or stop real units.
- A sibling build, skills-expectglobal (sk-nda.18), edits skills/dispatch/scripts/coordinator-start and its test: stay out of them.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-2f2.2 devserve up`; otherwise use the launch owner skills-devsub. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-2f2.2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, each failing first: up from a worktree root of an app registered at a subfolder uses the subfolder as working directory; same unit and database name from root and from the app folder; two apps in one repo and a folder inside neither refuses listing both; no match refuses naming the registered paths; each of the four failing steps is named; a failing step's output contains no database URL or password.
- The existing devserve suites pass (say which need tmux or Postgres and whether they ran), plus `python3 scripts/check.py` and `docket check` in the main checkout.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
