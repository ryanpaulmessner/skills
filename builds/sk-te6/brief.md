# Brief: sk-te6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-optionsides on feat/sk-te6-named-design-sides. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-te6`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-te6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-te6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-te6/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-te6 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-te6/report.md, not inside this worktree. Then run `hc send t75 "[sk-te6 report] /home/rpmessner/dev/utils/skills/builds/sk-te6/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A design question filed in docket's new form (one shared Before per change, one After per option) leads to a build that publishes, and the house skills tell coordinators to file that form.


## Read first
- AGENTS.md; `docket show sk-te6` in the main checkout (the new JSON and the rules docket's coordinator sent)
- skills/dispatch/scripts/closeout.py `check_captures` (the `design_options` loop and how `proposals` and `changes` are used afterwards), `verify_images`, and the design-round retire path
- skills/dispatch/scripts/launch.py `check_approval`
- skills/to-tickets/SKILL.md step 2 and skills/to-tickets/references/ (the design question recipe, which today says to copy Befores), skills/tight-spec/SKILL.md (visible-change paragraph), skills/pr/SKILL.md (marked build lines), skills/dispatch/closeout.md step 3, skills/dispatch/launch.md Design rule, skills/dispatch/brief-template.md (design round standing rules)
- `docket question new --help` (read only) for the current flags
- skills/dispatch/scripts/test_closeout.py `test_design_publish` and test_launch.py QUESTION fixture


## Tickets
sk-te6. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at `closeout.py publish` with the existing harness: the red is a question in the new form being refused with "invalid change or images".
- `writing-for-agents` for the skill text: this is a recipe (positive form); no fresh-session test required, but every sentence that states the old form must go.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against dd1403285e7e746f0142e9d4517c3e847152f2fa: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The new form, per option: an object mapping change name to `{"before": URL, "after": URL}`; `after` required, `before` optional; both non-empty strings; no other keys. An option may be an empty object (e.g. "Neither").
- Accept both forms: a change value is either a non-empty list of non-empty strings (old) or the object above. One question must not mix forms across its options and changes: refuse a mix.
- The approved option must still have at least one change (as today: `options.get(approved)` non-empty), in either form.
- Every URL from either form goes into the same `proposals` set the later checks use (find out what that set guards: mockup images must not be reused as the pull request's Before/After captures; keep that guarantee for `before` and `after` alike).
- Where docket's own answers leave a question (for example: is the shared `before` filed only on the first option that has that change, and may a later option repeat it?), do not guess: the rule from docket is "file the optional before once per change, then that option's required after; do not copy the Before; for a new screen omit before throughout". Accept `before` on any option; refusing duplicates is docket's job at filing.
- Skill text: to-tickets tells coordinators to file the new form with `--option` per option and `--evidence` per distinct URL, name each change in the ask, keep fixture, state, width and capture path identical on both sides, label mockups, 16-picture cap, one origin; remove the instruction to copy Befores. State plainly that old-form answered questions keep working and that forms are never mixed. The other skills change only where they state the list form.
- Check whether the design round's report format (`Image:` lines) or retire's image proof depends on the list form; change nothing there unless it does, and say which in the report.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py (`check_captures` and helpers), launch.py only if `check_approval` reads the options (it should not), their tests and fixtures, skills/to-tickets/**, and single sentences in tight-spec, pr, dispatch closeout.md / launch.md / brief-template.md where they state the old form.
- Sibling builds now: skills-anotherround (sk-etu) edits launch.py (new `round` command), closeout.py's reading of Report/Brief, launch.md, closeout.md, recovery.md; skills-runsheet (sk-206) edits go-queue.md. Stay off those parts; merge main before the final report.
- No docket records created. Never touch ~/dev/utils/docket.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-te6 devserve up`; otherwise use the launch owner skills-optionsides. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-te6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first: a pick filed in the new form publishes (with and without `before`); refused: a change with no `after`, an unknown key, a non-string or empty URL, mixed forms in one question, an approved option with no changes; every existing old-form test unchanged.
- `rg -n "copy.*Before|Before.*cop" skills` finds no instruction to copy Befores.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 -m unittest discover -s scripts`, `python3 scripts/check.py` pass; the dispatch suite also passes under Python 3.9 (`uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`).
- The report has a heading "For docket" stating exactly what the publish check now accepts and refuses.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
