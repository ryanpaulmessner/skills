# Brief: sk-1el

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-designrecord on feat/sk-1el-design-record. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-1el --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-1el question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. Do not build it.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-1el/report.md, not inside this worktree. Then run `hc send t75 "[sk-1el report] /home/rpmessner/dev/utils/skills/builds/sk-1el/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The design gate reads docket's own design approval record: a ticket labelled `design` can launch and publish only on the owner's pick of a pictured option, checked through docket's derived `design_approved` answer, exactly as docket's contract states. Built against fixtures now; the pull request is merged only after docket's read and pick slices are installed.


## Read first
- AGENTS.md; `docket show sk-1el` in the main checkout (the contract in short, and the carried-over acceptance)
- The contract itself, read only: `git -C ~/dev/utils/docket show origin/feat/docket-86l-design-approval-spec:docs/specs/design-approval.md`, section "Contract for the launcher" and anything it refers to (question creation flags, the pr-assets URL form, the publication checks). Follow the spec's words; where it and the ticket differ, the spec wins and you say so.
- What sk-77y built (merged): skills/dispatch/scripts/launch.py (`brief_design`, `check_approval`, `design_evidence`, `prepare --self --design`), closeout.py (`check_captures`), their tests; skills/dispatch/brief-template.md, launch.md, closeout.md; skills/to-tickets, tight-spec, flow, implement and pr skill text; builds/sk-77y/report.md
- skills/pr/SKILL.md (pr-assets branch and capture URLs); skills/writing-for-agents/SKILL.md


## Tickets
sk-1el. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seams of launch.py and closeout.py with their fakes; fixtures for `docket question show --json` and `docket show --json` follow the spec's JSON exactly.
- `writing-for-agents` for the text changes: fresh sessions 5 before / 5 after on one scenario (see Done when), wording kept free of the scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 550541d763fb602c37dd0fc11466068f7e1f3a5c: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Replace sk-77y's generic record with docket's contract; do not keep both forms. `Approved: <question id>` briefs are no longer accepted once this merges.
- Brief `## Design`: either exactly `None: nothing a user sees changes` (accept the sk-77y spelling with a trailing full stop too), or one line `TICKET QUESTION PROPOSAL OPTION` per ticket in the build that carries the label `design`.
- launch.py `start`, and `prepare --self` (`--design none` or repeated `--design 'TICKET QUESTION PROPOSAL OPTION'`): read each build ticket's labels in the main checkout. A `design` ticket with no line is refused; `None` with a marked ticket is refused; a line for an unmarked ticket is refused. For each line run `docket question show QUESTION --json` and require exit 0, the exact id and ticket, `kind: design`, `status: answered`, `answer: {"pick": [OPTION]}`, and derived `design_approved: true`, `proposal` equal to the line's 64 lowercase hex digits, `approved_option` equal to OPTION. Never read raw history or a saved verdict. Missing, stale or unreadable data refuses, with one line saying the owner picks a pictured option on the design question.
- closeout.py `publish` repeats the same record check immediately before publishing, then checks pr.md as the spec says: `Tickets:`, `Design:` and `Visual change:` lines in Summary, and an embedded Before/After pair in Evidence for each change selected by the approved option. If the selected change names cannot be read from the record with the fields the spec defines, require at least one Before/After pair and say in the report which field is missing.
- Keep the whole record lookup in one function shared by launch.py and closeout.py (one module both import, or one function the other calls), since docket-gkh will test this contract.
- Legacy builds (loop with no Design line) keep publishing with the warning.
- Skill text: launch.md Design bullet, to-tickets and tight-spec (label the ticket `design`; create the question with `--kind design`, named options, `--design-options` JSON and one `--evidence` per image at the pr-assets URL form; a pick of a pictured option is the approval, no separate Accept), pr (the three Summary lines and Before/After pairs). Coordinators and builds never add or remove the `design` label to dodge the gate; an uncovered visible change means stop, have the coordinator mark the ticket and re-ask.
- No change to docket. Do not create real questions.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py, closeout.py, a small shared module beside them if needed, and their tests; skills/dispatch/brief-template.md, launch.md, closeout.md; skills/to-tickets, tight-spec, flow, implement, pr SKILL.md; skills/dispatch/SKILL.md only if unavoidable (9,790 of 9,800 bytes).
- Sibling build in this repo now: skills-approvalguard (sk-gu6: pi/house-guard only). No overlap.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-1el devserve up`; otherwise use the launch owner skills-designrecord. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-1el/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first: marked ticket without a line refused; `None` with a marked ticket refused; line for an unmarked ticket refused; each of wrong id, wrong ticket, wrong kind, unanswered, different pick, `design_approved` false or absent, proposal mismatch, option mismatch, and non-zero exit refused; a matching record launches; publish repeats the check and refuses missing Summary lines or a missing Before/After pair; `None` and legacy paths unchanged; old `Approved: <id>` form refused with a message naming the new form.
- Fresh sessions, planning: asked to make a small visible change buildable. Count sessions that label the ticket `design` and create a design question with pictured options versus use a plain confirm or skip it. Target after: 5 of 5.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated.
- The report lists every place where the spec was ambiguous and the reading you chose, for docket-gkh.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
