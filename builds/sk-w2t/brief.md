# Brief: sk-w2t

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/smallrules on docs/sk-w2t-small-change-rules. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-w2t`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-w2t --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-w2t question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-w2t/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-w2t images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-w2t/report.md, not inside this worktree. Then run `hc send t75 "[sk-w2t report] ~/dev/utils/skills/builds/sk-w2t/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The written rules make a small change cheap: its report is the pull request body, the build gates only what it touched, small chores may share one ticket and pull request, and reference text gets one lookup check.


## Read first
- AGENTS.md; `docket show sk-w2t`
- skills/dispatch/SKILL.md and the brief template text a build receives (find where the "Skills", "Done when" and "Report back" wording lives: SKILL.md, launch.py's template, or both)
- skills/tickets/SKILL.md; skills/writing-for-agents/SKILL.md and references/testing-skills.md; skills/pr/SKILL.md
- catalog.toml entries for those skills (writing-for-agents is `merge` mode: keep its provenance comment)


## Tickets
sk-w2t. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `writing-for-agents`. These are four rule changes. Two are behaviour rules (a build writes pr.md and no long report; a build runs only its paths' gates): baseline and after reps in fresh sessions, 5 each, using a small made-up brief. Two are reference text (batching, trial sizing): one lookup check of five each. That split is itself rule (10); follow it.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against cdb39a6495b28485c0345c34c496b928da5f74f4: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
The owner approved these four (docket-q-b7a29bbe65677737). Write each in the fewest words that pass its reps.

- **Small change, defined once** in dispatch: one area, under about 100 changed lines outside tests, and no change to what a shared script does for other repos. The coordinator marks a brief small; the build does not decide it.
- **(4) Report.** For a brief marked small, the build writes `builds/<ticket>/pr.md` in the `pr` skill's shape and a "Review notes" section after it (findings per axis, anything not verified), and sends that path as its report. No separate report file. The coordinator edits it and strips "Review notes" before publishing.
- **(9) Gates.** Builds run the gates for the paths they touched (the brief names them) and never the Python 3.9 run; publish runs everything. State it in the brief template so a coordinator does not have to write it each time.
- **(7) Batching.** A coordinator may put small chores in the same area into one ticket and one pull request; the ticket lists each chore under Touches. Not across areas, and not with anything that is not small.
- **(10) Trials.** In writing-for-agents and its testing reference: the before and after trial in fresh sessions is for behaviour rules; reference text gets one lookup check of five. Remove wording that asks for ten sessions regardless.
- Budgets: dispatch SKILL.md cap 9,000 bytes (about 8,280 now); always-on descriptions 2,469 of 2,500 tokens, so change no description.
- Running siblings: sk-nnk (`onelaunch`: launch.py verbs and the launch and round lines of dispatch SKILL.md), sk-ofu (`closebook`: closeout.py and the close-out lines of dispatch SKILL.md), sk-4wr.8 (`pairtrial`: chat.md, trial.md). Edit only the lines this ticket needs; expect the coordinator to merge.


## Scope and boundaries
- Allowed: skills/dispatch/SKILL.md, the brief template text in launch.py (wording only, no behaviour), skills/tickets/SKILL.md, skills/writing-for-agents/SKILL.md and references/testing-skills.md. A flag such as a "small" marker in launch.py is out of scope; say in the report if the rule needs one.
- Fresh sessions for reps run in scratch folders, labelled `scratch=1` and `ticket=sk-w2t`, killed when done. Create no docket records in the real repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-w2t devserve up`; otherwise use the launch owner smallrules. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-w2t/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Before and after reps for the two behaviour rules and one lookup check each for the two reference rules are in the report, with counts.
- `python3 scripts/check.py` passes; `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` passes if launch.py's template text changed.
- This brief is marked small: write your report as `pr.md` plus "Review notes", as rule (4) says.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
