# Brief: sk-77y

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-designgate on feat/sk-77y-design-gate. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-77y --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-77y question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-77y/report.md, not inside this worktree. Then run `hc send t75 "[sk-77y report] /home/rpmessner/dev/utils/skills/builds/sk-77y/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A change to what a user sees cannot reach a build without a design pass the owner has answered on images, and cannot reach a pull request without screenshots. The launcher and close-out refuse otherwise; the skills route such work through `design-pack` first. Owner's words: "design revisions need to complete a design pass and present it to the owner and … any design changes that need to be merged should present screenshots".


## Read first
- AGENTS.md; `docket show sk-77y` in the main checkout (incident, proposed check, build list)
- skills/dispatch/brief-template.md, skills/dispatch/launch.md, skills/dispatch/scripts/launch.py (`prepare`, `fill`, `start`, `--self`) and test_launch.py
- skills/dispatch/scripts/closeout.py (`publish`, `build`) and test_closeout.py; skills/dispatch/closeout.md steps 3, 5 and 6
- skills/pr/SKILL.md (Evidence: screenshots, the pr-assets branch), skills/design-pack/SKILL.md (what a pack contains and where its files are saved), skills/tight-spec/SKILL.md lines about the design pack, skills/to-tickets/SKILL.md, skills/implement/SKILL.md, skills/flow/SKILL.md
- `docket question new --help` (evidence takes a repo path, ticket id or URL), `docket question show --help`
- skills/writing-for-agents/SKILL.md


## Tickets
sk-77y. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the command-line seams of launch.py and closeout.py with their existing fakes.
- `writing-for-agents` for every skill text change: name the failure, pick the form, fresh sessions 5 before / 5 after (interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`), no scenario commands executed, wording kept free of the exact test scenario. Two scenarios are required (see Done when); do not run a separate battery per skill file.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against b79bd794e86026fdda2f88609f66b86539f40692: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- "What a user sees" means: a window, page, terminal layout, theme or colour, or interface copy. Scripts, JSON, logs and skill text are not.
- Brief template: a new required fill section `## Design`, placed before `## Done when`. Its body's first line is exactly one of:
  - `None: nothing a user sees changes.`
  - `Approved: <docket question id>` followed by the paths or URLs of the images the owner saw.
- launch.py `start` refuses a brief whose Design section is missing or matches neither form. For `Approved:` it reads `docket question show <id> --json` and requires: the question belongs to one of the brief's tickets or their parent epic; status answered; the answer is an accept or a picked option (not a decline); and its evidence lists at least one image file or design-pack document that exists (repo path) or an http(s) URL ending in an image extension. The refusal says in one line what is missing and that the owner must answer on the design images first.
- `launch.py prepare --self` takes `--design none` or `--design <question id>` (same check), recorded in loop.md; missing is refused.
- closeout.py `publish`: read the build's Design line (brief or loop). For `Approved:`, pr.md must embed at least one image (`![`) inside its `## Evidence` section, and must not mention a screenshot, capture or visual change only under "Not verified" (refuse when Evidence has no image, whatever Not verified says). The refusal names the pr skill's capture steps. For `None:` publish is unchanged. A loop prepared before this change (no Design line) publishes with a one-line warning, so builds in flight are not stranded.
- Brief template Standing rules, one bullet: if the work turns out to need a change to what a user sees that the Design section does not cover, stop and send the coordinator a question with what would change; do not build it.
- Skill text, as little as possible, each a conditional keyed to "changes what a user sees":
  - to-tickets / tight-spec: such a ticket is not buildable until the design pack's UI views have been shown to the owner as images and he has answered a docket question whose evidence lists them; the ticket records that question id.
  - flow and implement: one pointer line each to that rule.
  - dispatch launch.md: how to fill `## Design` and where the id comes from; a coordinator never writes `None` for a change to what a user sees.
  - pr: a visual change, including one that goes beyond the title (a colour sweep, a restyle), is named in the title and the Summary with before/after captures; never only under Not verified.
- Docket will gate on the same approval later (docket-86l, not specified yet). Keep the whole approval lookup in one function in launch.py so its record can be swapped.
- No change to docket.


## Scope and boundaries
- Allowed: skills/dispatch/brief-template.md, launch.md, closeout.md; skills/dispatch/scripts/launch.py, closeout.py and their tests; skills/pr/SKILL.md, skills/to-tickets/SKILL.md, skills/tight-spec/SKILL.md, skills/flow/SKILL.md, skills/implement/SKILL.md; skills/dispatch/SKILL.md only if one clause is unavoidable (9,790 of 9,800 bytes). catalog.toml provenance comments only if `scripts/check.py` requires it for an adapted skill.
- Create no real questions, steps or holds; use fakes and scratch repos. This build itself changes nothing a user sees.
- Sibling change in this repo now: pull request 79 (sk-7rv) adds a few lines at the end of `ticket()` in closeout.py. Stay out of that function.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-77y devserve up`; otherwise use the launch owner skills-designgate. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-77y/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- Tests, failing first: `start` refuses a missing Design section, an unanswered question, a declined one, a question for another ticket, and evidence with no image; accepts `None:` and a valid `Approved:`; `prepare --self` without `--design` refused; `publish` refuses an `Approved:` build whose pr.md has no image under Evidence, accepts one with an image, is unchanged for `None:`, and warns for a loop with no Design line.
- Fresh sessions, planning: asked to turn "restyle the settings window" into buildable tickets. Count sessions that mark it buildable or brief a build before the owner has answered on images. Target after: 0 of 5.
- Fresh sessions, pull request body: a build changed a button colour across a window beyond what its title says and has captures available. Count bodies that name the change in title and Summary with embedded captures versus mention it only under Not verified. Target after: 5 of 5 name it with captures.
- A brief generated by `launch.py prepare` in a scratch repo shows the Design fill slot and the new Standing rule.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass; byte counts stated for each skill file touched and the always-on token total unchanged or lower.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
