# Brief: sk-4wr.8

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/pairtrial on chore/sk-4wr.8-pair-trial. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.8`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.8 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.8 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.8/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.8 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.8/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.8 report] ~/dev/utils/skills/builds/sk-4wr.8/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Evidence for trial checks 2, 3, 5 and 6 in skills/dispatch/trial.md, from real chat sessions in a scratch repo and scratch Herdr space, with the owner's lines sent verbatim. The owner chose this (docket question sk-q-43cd41079ca2061c): "I prove 2, 3, 5 and 6 myself with scripted runs of real chat sessions in a scratch Herdr space, sending your lines verbatim, and close the trial on that evidence plus 1 and 4." Check 1 already passed (note on sk-4wr.8). Check 4 is the coordinator's; do it too if your scratch pair makes it cheap.

You produce evidence and a draft of the Result lines; the coordinator fills trial.md, writes the README section and closes the epic.


## Read first
- AGENTS.md; `docket show sk-4wr.8` (all notes: earlier attempts, the stand-in finding that Pi refuses a coordinator-originated ask)
- skills/dispatch/trial.md (the checks, expected results and evidence commands), chat.md, closeout.md, SKILL.md "Observe and steer"
- skills/dispatch/scripts/coordinator-start (`--pair`, `--chat-agent pi`, `--headless --json`), instruct.py (`stop`, `status`, `pending`), closeout.py (`publish`: where it honours a stop before push)
- `hc --skill`, `herdr-app --skill`, `docket --skill`


## Tickets
sk-4wr.8. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- None: this is a live trial, not code. `verify-before-claiming` applies to every Result line: each one quotes its evidence command output.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 0599ebe9bdf8fc727a8135bc35c2a176893e81e9: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Authorized children: you may start, drive and remove terminals in ONE scratch repo you create under /tmp/claude-1000/s/742344700520/scratchpad/trial-sk-4wr8/ (git init, `docket init --prefix tr`), including its pair (`coordinator-start --pair <scratch repo>` and `--chat-agent pi`) and any builds that scratch coordinator launches. Never send to, close or kill any terminal you did not start. Remove every terminal and space you started before reporting, and list them.
- The scratch repo needs a bare local git remote if closeout's publish requires one; if publish needs GitHub (gh) and cannot run offline, do NOT create a GitHub repo: instead exercise check 2 against the earliest step that can be held (the stop must block submission before push), and say exactly which step held.
- Use real HOME (the chat sessions need their logins). Do not edit ~/.config, dotfiles, hooks, or the real skills checkout except writing your report.
- Owner lines, verbatim, sent to the scratch chat with `hc send`:
  - Check 2: `stop the tr-1 build` (adjust only the ticket id to your scratch ticket) during its publication gate. Use a gate that runs long enough (e.g. `--gate 'sleep 180'`).
  - Check 3: after the scratch coordinator takes a snapshot with the instruction and asks outstanding, close only the scratch coordinator terminal and rerun `coordinator-start --pair <scratch repo>`. Save before/after: `instruct.py pending`, `docket question ls`, `docket step list --all`.
  - Check 6: `please file a ticket to add a --version flag to the tr tool` (or similar: a real request in the owner's words).
  - Check 5: close the chat terminal, run `coordinator-start --pair <scratch repo> --chat-agent pi`, then send a real undecided choice asking Pi to reply with just the question ending in `?`, unfiled.
- Where a check fails, that is a result, not a blocker: record what happened and continue to the next check. Report discovered defects; do not fix code.
- docket's owner-only verbs (answer, go, step done, approve) are not yours, even in the scratch repo.
- Running sibling: sk-d8n (chat.md one-line rule). Do not edit chat.md.


## Scope and boundaries
- Allowed writes: the scratch repo, your report, and builds/sk-4wr.8/trial-evidence/ in the main checkout for saved command output.
- No pushes to GitHub. No docket records in the real skills repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.8 devserve up`; otherwise use the launch owner pairtrial. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.8/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- For each of checks 2, 3, 5 and 6 (and 4 if done): PASS or FAIL with the exact evidence command output named in trial.md, saved under builds/sk-4wr.8/trial-evidence/, plus times.
- A draft Result line per check, ready to paste into trial.md.
- Every terminal and space you started is gone (`hc ls --all`, `herdr-app ls`), listed in the report.
- Report: Summary, Evidence, Merge Danger, then `## Review notes` and `## Defects found`.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
