# Brief: sk-ofu

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/closebook on feat/sk-ofu-closeout-bookkeeping. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-ofu`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-ofu --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-ofu question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-ofu/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-ofu images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-ofu/report.md, not inside this worktree. Then run `hc send t75 "[sk-ofu report] ~/dev/utils/skills/builds/sk-ofu/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Close-out needs no hand work around it: publish carries the ticket's records and its evidence pictures, holds follow the pull request by themselves, and a build whose publish is running is not called unreported.


## Read first
- AGENTS.md; `docket show sk-ofu` (the note lists the dotfiles coordinator's four requirements)
- skills/dispatch/scripts/closeout.py: `check_captures`, `documents`, `commit_files`, `verify_images`, `owner_ask`, `ticket`, `check_retire`, `records_*`; sync-main.py: `managed`, `local_records`, `plan`; go-state.py: `unreported` and the `docket stalled` path; their tests
- skills/pr/SKILL.md, the Evidence section (the pr-assets rules and the table shape)
- `docket hold --help`, `docket stalled --help`
- A past pull request with pictures made by hand, for the target shape: `gh pr view 66 --repo rpmessner/docket --json body` (read only)


## Tickets
sk-ofu. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py, sync-main.py and go-state.py command lines with the existing fakes and scratch repos.
- Probe, do not trust the fakes alone, for anything read back from docket or GitHub: a fake that modelled GitHub wrongly broke merging on 2026-12-16 (sk-4wr.10). Probe real docket in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against cdb39a6495b28485c0345c34c496b928da5f74f4: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
The owner approved all four parts (docket-q-b7a29bbe65677737). Commit them separately, in this order; if you near your context limit, stop after a complete part and say which remain.

1. **Records ride with the change.** `publish`'s documents step commits, onto the change's branch, the ticket file(s) for the build's tickets and everything `sync-main.py managed` accepts under `builds/<ticket>/` (brief, loop, report, pr.md, gates.json, coordinator message files; gate-fail logs stay excluded). Before committing, replace the home folder prefix with `~` in those files' committed content (the working copies in the main checkout stay as they are); public repos' commit guard refuses local paths. After the merge, `sync-main.py` must drop the local copies as it does after a records pull request, reporting no kept copies or conflicts; where only the scrubbed prefix differs, the merged copy wins. Retire's close note changes the ticket file after merge: retire commits nothing, and the next publish in the repo carries any closed ticket files that differ from main (name them in its output). `records` stays for records with no change to ride on.
2. **Pictures.** When the ticket's evidence folder holds captures, `publish` copies them to the `pr-assets` branch under `<ticket>/`, pushes it, and writes the Change / Before / After table into the posted body from a small manifest the coordinator supplies (rows: caption, before file or "new", after file). The coordinator writes prose only. It verifies each URL as `verify_images` does today. With no manifest, publish behaves as today. Find where captures live today from `check_captures`; do not invent a second folder.
3. **Holds.** `publish` sets the hold that points at the pull request, where the coordinator sets it by hand today (find the exact form in `owner_ask` and the SKILL.md text). `retire` clears a hold whose pull request has merged and no longer refuses because of it. A hold that waits on anything else is left alone.
4. **Running publish.** While `publish` runs for a ticket, `go-state.py` must not list it under `unreported`. Establish first where that list comes from on this machine (`docket stalled --json` or the legacy scan). If skills can mark the state in a way the reader already honours (a loop record line, the lock), do that. If only a docket change can do it, build nothing for this part and say so in the report with the exact field docket would need.

- Do not weaken: the gate re-run, the Approve check at the exact commit, `regate`, the gate record.
- Running siblings: sk-nnk (`onelaunch`, edits launch.py and the launch lines of SKILL.md) and sk-4wr.8 (`pairtrial`, edits chat.md, adds trial.md). Stay out of launch.py and those files.


## Scope and boundaries
- Allowed: closeout.py, sync-main.py, go-state.py and their tests; the close-out lines of skills/dispatch/SKILL.md (cap 9,000 bytes, about 8,280 now; remove hand steps the scripts now do); the Evidence lines of skills/pr/SKILL.md that describe copying pictures by hand.
- Never push, never touch the real `pr-assets` branch or a real pull request; use local bare remotes as the tests do. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-ofu devserve up`; otherwise use the launch owner closebook. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-ofu/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests per part: (1) a scratch publish puts the ticket file and build documents on the branch with `~` in place of the home prefix, and a sync after merge drops the local copies with nothing kept; a closed ticket's later change rides the next publish. (2) a publish with a two-row manifest posts a body containing the table with URLs at the pushed pr-assets commit. (3) publish sets the hold; retire after merge clears it; an unrelated hold survives. (4) as decided above.
- `python3 scripts/check.py` and `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass. Skip the Python 3.9 run; publish runs it.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
