# Brief: sk-0ji

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-designround on feat/sk-0ji-design-round. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-0ji --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-0ji question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-0ji/report.md, not inside this worktree. Then run `hc send t75 "[sk-0ji report] /home/rpmessner/dev/utils/skills/builds/sk-0ji/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A ticket labelled `design` can get its design pass built before the owner's pick exists, through a sanctioned path that can never merge a visible change. Today launch refuses such a ticket outright, so the label has to be left off until the pick, which defeats it.


## Read first
- AGENTS.md; `docket show sk-0ji` and `docket show sk-2ig` in the main checkout (the gap and the observations from the real proof)
- skills/dispatch/scripts/launch.py (`brief_design`, `check_approval`, `prepare`, `start`, `--self --design`), closeout.py (`publication_design`, `check_publish`, `publish`, `check_retire`, the no-pull-request retire path for a clean build at its base SHA), and their tests
- skills/dispatch/brief-template.md (Design slot, Standing rules), launch.md (Design bullet), closeout.md steps 3, 5, 6 and 8
- skills/design-pack/SKILL.md, skills/to-tickets/SKILL.md steps 1–3 (design question, pr-assets URL form), skills/pr/SKILL.md (pr-assets branch), skills/dispatch/SKILL.md Go queue `needs_design` bullet
- `docket ready --help` and `docket --skill` on the installed docket (needs_design, kind design)
- skills/writing-for-agents/SKILL.md


## Tickets
sk-0ji. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command lines of launch.py and closeout.py with their existing fakes.
- `writing-for-agents`: one scenario, fresh sessions 5 before / 5 after (you are authorized to start them: interactive `hc run --bg`, pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`, labels scratch=1 and ticket=sk-0ji, at most five at a time, `hc kill` when read, addresses in the report).
- `codebase-design` / `principles` for the first decision below.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against bda95809762ad1b2a73f83937cc6a5a6b1b58e1e: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- First, before coding, decide between two shapes and send the choice with reasons as `[sk-0ji question]` if, and only if, you conclude B is better; otherwise proceed with A:
  - A (preferred by the coordinator): a design-round launch on the labelled ticket itself. Brief Design section is exactly `Design round: mockups only`. `launch.py start` accepts it only for a build whose tickets are all labelled design and need no pick; `prepare --self --design round` likewise.
  - B: no new mode; the design pass is a separate unlabelled ticket that the labelled ticket is blocked by.
  Weigh: whether docket's needs_design state and the Go queue stay truthful, how many records the owner sees, and whether a visible change can leak.
- For A, the invariants:
  - A design-round build produces only design material: design-pack documents under the ticket's builds folder, prototype or mockup code that stays on its branch, captures committed to the repo's `pr-assets` branch in the ticket's folder, and a report listing image URLs (commit-pinned form), proposed option names and change names ready for `docket question new --kind design`.
  - `closeout.py publish` refuses a design-round build, always: "a design round never publishes; file the design question with its images". No flag overrides it.
  - `closeout.py retire` can close out a design-round build with no pull request even though its branch has commits (the existing no-pull-request path only allows an unchanged branch): it keeps the ticket open (the real build is still to come), removes the terminal and worktree, and deletes the local branch only after confirming the images the report lists exist on `pr-assets` (or with an explicit `--discard-design-branch`). Decide the safest form and state it.
  - After the pick, the ordinary launch for the same ticket uses the `TICKET QUESTION PROPOSAL OPTION` line as today, in a fresh worktree; `prepare` must allow a second build for a ticket whose design round was retired.
  - Pushing images to `pr-assets` is done by the coordinator, not the build (builds never push): the build commits them on a local branch or leaves them in a folder the report names, and the coordinator publishes them. Say exactly which, and add the coordinator's step to closeout.md.
- Skill text: to-tickets and dispatch state the order: label design → design round → kind-design question with those images → owner's pick → build. The dispatch `needs_design` bullet for `missing` points at the design round. dispatch SKILL.md is 9,793 of 9,800 bytes: you must shorten elsewhere in the Go queue section to fit; never above the cap.
- The rule stays: a build of the change itself needs the owner's pick. Nobody removes the design label or writes None to get a mockup built.
- No change to docket. If needs_design cannot tell "design round running" from "missing", report it for the docket coordinator; do not work around it.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, closeout.py and their tests; skills/dispatch/brief-template.md, launch.md, closeout.md, SKILL.md; skills/to-tickets/SKILL.md, skills/design-pack/SKILL.md (one clause), skills/tight-spec/SKILL.md only if a line there contradicts the new order.
- Not allowed: go-state.py unless a test proves it misreports a running design round (then ask), pi/, docket, dotfiles.
- No sibling builds are running in this repo.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-0ji devserve up`; otherwise use the launch owner skills-designround. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-0ji/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first: a design-labelled ticket with no question starts a design round; a design round for an unlabelled ticket is refused; an ordinary start for the labelled ticket is still refused without a pick; `publish` refuses a design-round build whatever its pr.md says; `retire` closes out a design-round build with commits and no pull request, keeps the ticket open, and a later ordinary `prepare`/`start` for the same ticket works after the pick; `prepare --self --design round` follows the same rules.
- A scratch run end to end with fakes: design round → retire → ordinary launch with a pick line → publish with captures.
- Fresh sessions: given the changed skills and a Go ticket labelled design whose queue state is needs_design/missing, count sessions that launch a design round first, versus remove the label, write None, or brief the real build. Target after: 5 of 5.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated.
- The report has a section "For docket" with what the docket coordinator should know (states seen during a design round, the retire behaviour).

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
