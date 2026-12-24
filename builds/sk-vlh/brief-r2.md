# Brief: sk-vlh

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/roughedges on fix/sk-vlh-closeout-rough-edges. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-vlh`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then only the gates named under Done when for paths you touched. Builds never run the Python 3.9 check. Publish runs every gate.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-vlh --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-vlh question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-vlh/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-vlh images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-vlh/report-r2.md, not inside this worktree. Then run `hc send t75 "[sk-vlh report] ~/dev/utils/skills/builds/sk-vlh/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
Three close-out rough edges hit on 2026-12-16 are gone: a refused documents commit no longer leaves the build worktree dirty, retire can file a full owner run sheet, and the launch reference leads with the single command.


## This round
Fix round 1 after coordinator review of 4906899, fe09996, dcf2b1a. One Critical finding in the first commit; the other two commits are accepted as they are.

**Critical: `docket check --all` in the build tree would refuse every publish in this repo.** Run in the skills main checkout today it exits 2 with four errors, none of them records of any build: `.agents/skills/beads/SKILL.md`, `THIRD_PARTY_NOTICES.md`, `docs/briefs/sk-devserve-mac.md`, `docs/sessions/sk-devserve-mac.md` ("not a document layout path"). Your Merge Danger note said an unrelated invalid document can stop publication; in this repo and likely others that is the normal state, not an edge. The scratch tests passed because the scratch repo has no such files.

Fix: run `docket check --all --json` in the build tree after copying and refuse only when an entry in `errors` has a `file` that is one of the paths this publish copied (`a.files`). Name each such path and its `reason` and `command` in the refusal. Errors about any other path are ignored here; they are the repo's business and the commit hook's. If the command cannot run or its output is not the expected JSON, do not block: skip the pre-check, say so in one line, and let the commit hook decide (the rollback from this round already covers a refused commit). Confirm the JSON shape against real docket in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME: `{"valid":false,"errors":[{"file":…,"reason":…,"command":…}],…}` is what the installed docket printed here.


## Read first
- AGENTS.md; `docket show sk-vlh`
- skills/dispatch/scripts/closeout.py: `documents`, `commit_files`, `check_publish` (the dirty worktree refusal), `owner_ask`, `ticket`, the retire argument parser; ask.py (`step`); their tests
- `docket step create --help` (the `--action/--run/--expect` groups, `--machine`, `--report`, `--note`, the 120 character instruction limit) and `docket check --help`
- skills/dispatch/launch.md and closeout.md (the retire lines); skills/tickets/SKILL.md's owner step line


## Tickets
sk-vlh. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the closeout.py command line with the existing scratch repositories. Reproduce each of the first two failures before fixing it.
- launch.md is reference text: one lookup check of five fresh sessions after editing ("launch a build for ticket x-1 from fills.md; what do you run?"), no baseline.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 844b874a0fbc5bfe55ce56f5c49c68a2200f1f8e: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
One commit per chore.

1. **Failed documents commit.** Reproduce: a scratch repo whose commit hook refuses one copied record; publish fails at documents and a rerun says "dirty worktree". Fix: when publish's own commit of documents fails, it removes exactly the copies it made from the build worktree (unstage them, restore files that existed on the branch, delete files it created) and reports the hook's message; nothing the build itself left is touched. Before staging, run `docket check` in a way that covers the records about to be committed if docket offers one (find out from `--help`; if it only checks the main checkout, run it there and name the failing path in the refusal). The rerun after the cause is fixed must succeed without hand cleanup.
2. **Retire with a full step.** `retire --keep … --step` accepts repeatable `--action TEXT [--run COMMAND] --expect RESULT` groups and `--machine`, `--report`, `--note`, passed through to `docket step create` in the order given; `--copy` and `--then` stay. Before retire does anything else (before sync), it validates what docket would refuse cheaply: the instruction is one nonempty line of at most 120 characters, each action has an expect. A refused step must leave nothing half done.
3. **launch.md** leads with `python3 "$D/launch.py" go <ticket> --name <build> --branch <branch> --model <model> --from <fills file>` for a build and `launch.py round <ticket> --from <findings file>` for a fix round; prepare, fill and start are described once as the recovery path after a failure. Remove sentences made redundant; do not add length overall.

- No siblings are running.


## Scope and boundaries
- Allowed: closeout.py, ask.py, their tests, launch.md, closeout.md where it describes retire's step. Not skills/dispatch/SKILL.md (about 8,960 of 9,000 bytes).
- Never push or touch a real pull request. Create no docket records in the real repo; probe docket only in a scratch repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-vlh devserve up`; otherwise use the launch owner roughedges. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-vlh/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- A test where the build tree holds an unrelated invalid document (a stray `NOTES.md` at the root) and valid records: publish succeeds. A test where a copied record is invalid: publish refuses before staging, names that path, and leaves the worktree as it was.
- Run the real check once in your own worktree (`docket check --all --json`, read only) and show in the report that none of its errors would block a publish of this ticket.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` pass. Report in the same small shape.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
