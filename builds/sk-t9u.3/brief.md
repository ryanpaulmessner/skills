# Brief: sk-t9u.3 — Close-out is commands: publish, retire, records

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-closeout on feat/sk-t9u.3-closeout-commands. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question new`, `docket hold`, `docket release` or `docket go` on this repo: use a scratch docket repo for any probe.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop any test program of yours with `hc kill`, one plain command per line, and list addresses in the report.
- If a guard refuses a command, read the refusal: if it states the accepted form (for example 'run the commit as a separate command with a literal path'), use that form; otherwise do not route around it, and report the exact command and refusal. Keep `git commit` in its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-t9u.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-t9u.3/report.md, not inside this worktree. Then run `hc send t75 "[sk-t9u.3 report] /home/rpmessner/dev/utils/skills/builds/sk-t9u.3/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator closes out a build with commands that cannot skip a check: one publishes the branch as a pull request, one retires the build after the merge, one publishes the coordinator's own records separately. The judgment steps (reading the report, code review, try-it) stay with the coordinator.

## Read first
- AGENTS.md; `docket show sk-t9u.3` in /home/rpmessner/dev/utils/skills, including the note with the owner's records decision
- skills/dispatch/SKILL.md Close out (all nine steps), Owner asks, and "never a question for a PR"; skills/pr/SKILL.md (template, Try it rule)
- skills/dispatch/scripts/sync-main.py and its test (just merged; retire calls it), preview-cleanup.py, coordinator-start and its test (style: standard library, CLI seam, fake tools on PATH, real git in temporary repos)
- The loop record format: /home/rpmessner/dev/utils/skills/builds/sk-t9u.1/loop.md (the commands read build name, worktree, branch, terminal and report path from it)
- What the coordinator typed by hand today, to replace: see `docket show sk-t9u.3` Incident

## Tickets
sk-t9u.3. Start with `docket update sk-t9u.3 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: tests first at the command-line seam, real git in temporary repos (with a bare repo as the remote), fake `gh`, `hc` and `docket` on PATH.
- The `principles` skill's state-machine rule applies: declare each command's steps, guards and effects as a table with a pure step function, as sync-main.py does.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 5f490f3cc23c9b5fe9d28cc18db90c77083b9f8d: Standards, Spec and Risk (these commands push, merge and delete). Run axes in this session. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for the skill text.

## Decisions already made
One script, skills/dispatch/scripts/closeout.py, standard library only, three subcommands, each run in the ticket repo's main checkout and reading builds/<ticket>/loop.md:
- `publish <ticket> --title <text>`: refuses unless the report file and builds/<ticket>/pr.md exist in the main checkout, pr.md has the template's Summary, Evidence and Merge Danger headings and ends with the attribution line, and the build worktree is clean on its recorded branch (never a default branch). Merges the default branch into the build branch (stops on conflict, leaving it for the coordinator); copies only that ticket's report.md and pr.md into the branch's builds/<ticket>/ and commits them with the standard co-author trailer; runs the gate command given by `--gate '<command>'` (repeatable; refuses if none given) in the worktree; pushes `git push -u origin <branch>:<branch>`; finds an existing pull request for the branch or opens one with `gh pr create --body-file`; prints the URL and the one line to send the owner. It adds no other coordinator records. It never files a docket question.
- `retire <ticket> --close '<reason>' | --keep '<hold reason>'`: refuses unless `gh pr view` says the branch's pull request is MERGED; where the repo is in docket's config, also requires an answered `accept` question whose pull URL equals that pull request (`docket question ls --json`), else refuses naming what is missing; a repo outside the config skips that check only with `--approved-in-chat`. Then: sync-main.py on the main checkout (stop on non-zero); `docket close` with the reason, or `docket update --status open` plus `docket hold` with the keep reason; preview-cleanup.py for the build name and for try-it-<ticket>; removes finished child terminals of the build's terminal, then the terminal (`hc kill`, `hc rm`); deletes an untracked `.pi` folder in the worktree if that is the only untracked content; `git worktree remove` without force; `git branch -d`. Any refusal or failure stops there and says what is left; rerunning is safe (each step checks whether it is already done).
- `records --title <text>`: the owner's rule (2026-12-13): coordinator records reach main in a small records-only pull request at epic close or session handoff. Creates a branch `chore/<ticket-or-epic-id>-records` given by `--ticket <id>` from the default branch in a temporary worktree; copies the main checkout's local changes under tickets/, questions/ and builds/ (not builds/*/evidence/); commits; pushes; opens the pull request with a generated body (pr template; lists counts per folder and the ticket ids closed); prints the URL. After it merges, sync-main.py drops the now-identical local copies. Refuses if there is nothing to publish.
- Exit codes for all three: 0 done; 2 refused, nothing changed; 1 failed part-way, with the completed steps listed.
- dispatch Close out: steps 6 to 9 name the commands and keep only the judgment text; the sentence about including ticket-file changes in a coordinator commit becomes the records rule. Do not restructure steps 1 to 5.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py and its test, skills/dispatch/SKILL.md (Close out steps 6 to 9), skills/tickets/SKILL.md or skills/flow/SKILL.md only if a sentence there contradicts the records rule.
- A sibling build, skills-launch (sk-t9u.2), is changing skills/dispatch/SKILL.md (Prepare and brief, Launch), brief-template.md and test_try_it_brief.py: keep your edits to Close out.
- Never run these commands against /home/rpmessner/dev/utils/skills, the real remote, or real terminals from your tests. The coordinator will close out this very build with them as the real check.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- Tests, each seen failing first: publish refuses on missing report, malformed body, dirty worktree, default branch, no gate, failing gate; publish happy path pushes to the bare remote and calls gh once; an existing pull request is reused. retire refuses on unmerged, on no matching accept, on a declined or reopened answer, on a wrong pull URL, on a live child terminal, on a dirty worktree; happy path leaves no worktree, branch or terminal and the ticket closed; a rerun after a mid-way failure finishes. records refuses on nothing to publish; happy path publishes only the three folders.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in /home/rpmessner/dev/utils/skills pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Include a `## Try it` block: the exact three commands the coordinator should use to close out this build, with what each prints. Then send the report path as specified above.
