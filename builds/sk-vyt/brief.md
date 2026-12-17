# Brief: sk-vyt

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-approvalrecord on feat/sk-vyt-approval-record. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-vyt --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-vyt question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. Do not build it.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-vyt/report.md, not inside this worktree. Then run `hc send t75 "[sk-vyt report] /home/rpmessner/dev/utils/skills/builds/sk-vyt/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The skills' merge check allows a merge only on docket's single approval record: `docket pull show URL --json` answering with the exact five-key approved object for the head being merged. The approval question is no longer read. Built and tested against fixtures now; it is merged later, in step with docket's cutover.


## Read first
- AGENTS.md; `docket show sk-vyt` in the main checkout (contract in short, install order)
- The contract, read only: /home/rpmessner/dev/utils/docket-approvalcutover/docs/specs/pull-approval.md, section "Contract for the guards", and whatever that section refers to (canonical URL, configured checkout resolution, watch-only repos). The spec wins over the ticket; say where they differ.
- skills/dispatch/scripts/closeout.py: `approved`, `merge`, the code around `docket question ls` near line 270–300, `--approved-in-chat`; test_closeout.py and its FAKE docket/gh
- Every other reader of the approval question: `rg -n "headRefOid|history|approved-in-chat|answer=accept|question show" skills/ pi/` (closeout.md step 6 records-PR check, global.md, tickets skill, orient)
- Installed behaviour today, read only: `docket pull show --help`


## Tickets
sk-vyt. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at closeout.py's command line (`approved`, `retire`) with the existing fakes; fixtures for `docket pull show` follow the spec's JSON byte for byte.
- `writing-for-agents` only for the text you change; no fresh-session battery is required for replacing one manual check with one command, but state the before/after wording.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against cdbc08b87c43d094a48610b869ef533846e10023: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One function decides approval, used by `approved`, `retire` (its merged/approved check) and a records pull request. It runs `docket pull show <canonical URL> --json` in the ticket repo's main checkout with a timeout, and allows only: exit 0, stdout that parses as exactly one JSON object with exactly the keys version, pull, head, approved, reason (reject duplicate keys with `object_pairs_hook`), `version` the integer 1 (not true, not 1.0), `pull` equal to the canonical URL, `head` 40 lowercase hex, `approved` the boolean true, `reason` exactly `owner_approved`. Everything else refuses, including the old nested verdict shape, extra keys, trailing output, a timeout and a failed command with empty stderr.
- No fallback: remove the question-record path (`question ls`, history, last accept entry) from the merge check entirely. Do not keep it behind a flag.
- The printed merge command stays `gh pr merge <n> --merge --match-head-commit <head>` with the head from the record; `approved` no longer needs its own `gh pr view` head read if the spec says docket checks live head and OPEN (follow the spec; if it leaves this open, keep the live `gh` read as an additional refusal only, never as an allow).
- Records pull requests: add a way to run the same check for a pull request with no build loop (for example `closeout.py approved --pull <url>`), and replace the manual steps in closeout.md step 6 and global.md with it.
- `--approved-in-chat` (repos outside docket config): the spec says an unconfigured repo answers `approved:false` and refuses. Read the spec on watch-only and unconfigured repos and follow it; if it leaves chat approval outside its scope, keep the flag's current meaning for unconfigured repos only and state that reading in the report for the docket coordinator.
- The refusal tells the coordinator what the owner does: press Approve on docket's Pull requests tab for the current head. Stale and missing approvals read the same way.
- Do not create questions, approvals or pull requests. Never write under any docket approvals folder (the guard refuses it).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py and test_closeout.py; skills/dispatch/closeout.md, global.md, SKILL.md (9,790 of 9,800 bytes: shorten, do not grow); skills/tickets/SKILL.md and skills/orient/SKILL.md only where they describe the approval question as the merge record.
- Sibling build in this repo now: skills-designrecord (sk-1el) changes closeout.py's publish path (`check_captures`, `check_publish`, `publish`) and launch.py. Stay out of those functions; expect a merge with main before your final report.
- This pull request will be approved by the owner and then must not change: make the final report from a branch already merged with main, with nothing left to fix.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-vyt devserve up`; otherwise use the launch owner skills-approvalrecord. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-vyt/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first: the exact object allows and prints the pinned merge command; each of these refuses: approved false, head null, head mismatching, wrong URL, version 2 / "1" / true, reason other than owner_approved, an extra key, a missing key, a duplicate key, two objects, trailing text, the old nested verdict shape, non-zero exit with and without stderr, timeout; an answered approval question with a matching head and no record refuses (no fallback); the records pull request form works the same way.
- `rg` shows no remaining reader of question history for merge approval in skills/ or pi/.
- A table in the report for docket's verify-merge comparison: each fixture case, the expected verdict, the observed verdict.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
