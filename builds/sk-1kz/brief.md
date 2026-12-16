# Brief: sk-1kz

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-oneask on fix/sk-1kz-one-action-per-ask. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-1kz --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-1kz question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-1kz/report.md, not inside this worktree. Then run `hc send t75 "[sk-1kz report] /home/rpmessner/dev/utils/skills/builds/sk-1kz/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The owner sees exactly one action per ask, written as what he should do. A coordinator can no longer put a second record (an owner hold or a step) beside a question or a step for the same ask.


## Read first
- AGENTS.md; `docket show sk-1kz` in the main checkout, including both notes (the owner's two corrections and docket's guidance)
- skills/dispatch/scripts/closeout.py (`owner_ask`, `ticket`, the `--keep` forms) and test_closeout.py
- skills/dispatch/SKILL.md "Owner asks" and the Hold rule with its sub-bullets and the `stale_holds` paragraph (file is 9,728 of 9,800 bytes); skills/dispatch/closeout.md steps 5 and 8; skills/tickets/SKILL.md "Owner asks" and the hold paragraph
- Installed docket behaviour, read only: `docket hold --help`, `docket step create --help`, `docket step list --json` (a `hold --waits-on owner` appears there as a step with id `…-s-hold-<ticket>-…` and the hold reason as its instruction; it has no copy command); an open question or step on a ticket already makes it `waiting_on_you` in `docket ready --go --json`
- skills/writing-for-agents/SKILL.md


## Tickets
sk-1kz. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seam of closeout.py with its fake docket.
- `writing-for-agents` for the skill text: fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed. Keep the skill wording free of the exact test scenario.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 70a7b251f567cfd4b892d930dae316c62c4aa8d5: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- One ask is one record, the owner's words: "stop posting actions that say I need to answer a question; it's one or the other".
- closeout.py `retire --keep '<reason>' --step …` creates the step and does NOT hold. `--question …` creates the question and does NOT hold. In both cases the `--keep` reason is recorded with `docket note <ticket>` (it is the coordinator's note, never shown as an action), and the printed line still gives the step or question id. If the ticket already carries a hold waiting on the owner, release it. `--waits-on <ticket>` holds on that ticket as today.
- Before creating a step or question, if the ticket already has an open step or open question, do not create another: print the existing id and stop with a message to reuse or finish it (exit 2), except for the existing exact-match retry reuse.
- Skill text, both skills, as short as possible:
  - An owner ask is exactly one record: a question (a decision) or a step (something to try or run), never both, and never a hold pointing at either.
  - `docket hold --waits-on owner` is itself shown to the owner as an action. Use it only when no question or step exists, and write its reason as the instruction he reads: what to open, what to do, what he should see. Never write it as a note to yourself.
  - The `stale_holds` rule currently says to file an owner step or question "and re-hold with `--waits-on owner`": change it to file the step or question and release the hold.
- Text shown to the owner (step instruction, question title and ask, owner-hold reason) says what to do and what he should see, in plain words, with no ticket shorthand he would have to decode.
- SKILL.md must stay under 9,800 bytes; show no rule was lost.
- No change to docket (its half is docket-s1m).


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py and test_closeout.py; skills/dispatch/SKILL.md (Owner asks, Hold rule, `stale_holds` paragraph only); skills/dispatch/closeout.md steps 5 and 8; skills/tickets/SKILL.md.
- Create no real steps, questions or holds in this repo; use the fake docket or a scratch repo.
- Sibling builds in this repo now: skills-slots (sk-iby: removes "including for capacity" from the Hold rule's first sentence, edits launch.py, go-state.py, brief-template.md), skills-nodiff (sk-u5m: `check_retire`/`verify_merged` in closeout.py, `unreported` in go-state.py), and pull request 68 (sk-v52: adds a `finished_epic` line in closeout.py's `ticket`, edits the Wake-ups line and closeout.md step 7). Keep your diff inside `owner_ask`, the keep branch of `ticket`, and the named skill paragraphs.
- Run heavy commands under `nice -n 19`, one at a time; focused tests while working, the full suite once at the end.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-1kz devserve up`; otherwise use the launch owner skills-oneask. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-1kz/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: `--keep --step` creates one step, makes no hold call, notes the reason; `--keep --question` likewise; an existing owner hold is released; an open question on the ticket refuses a new step (and the reverse) with the existing id; exact-match retry still reuses; `--waits-on <ticket>` unchanged.
- Fresh sessions: a build reports, the coordinator needs the owner to choose between two options before closing. Count the records each session would create for the owner. Target after: 5 of 5 create exactly one (a question), no hold, no step. Second scenario: nothing but a fact from the owner is needed and no question fits; target: one owner hold whose reason reads as an instruction.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; SKILL.md byte count stated.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
