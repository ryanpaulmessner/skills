# Brief: sk-t9u.2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-launch on feat/sk-t9u.2-launch-command. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question new`, `docket hold`, `docket release` or `docket go` on this repo: use a scratch docket repo for any probe.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop any test session of yours with `hc kill`, one plain command per line, and list addresses in the report.
- If a guard refuses a command, do not route around it in any form; report the exact command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-t9u.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-t9u.2/report.md, not inside this worktree. Then run `hc send t75 "[sk-t9u.2 report] /home/rpmessner/dev/utils/skills/builds/sk-t9u.2/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A coordinator launches a build with one command that cannot forget a standing rule, a label, the capacity check or the startup check, and cannot start a build whose brief still has blanks.

## Read first
- AGENTS.md; `docket show sk-t9u.2` in /home/rpmessner/dev/utils/skills
- skills/dispatch/SKILL.md: Prepare and brief (the template and its Standing rules block), Launch, Go queue; skills/dispatch/scripts/coordinator-start and its test (style)
- Real briefs from today as examples of filled slots: /home/rpmessner/dev/utils/skills/builds/sk-nda.5/brief.md, /home/rpmessner/dev/utils/skills/builds/sk-8d0.1/brief.md (two tickets), /home/rpmessner/dev/utils/skills/builds/sk-9ro.3/brief.md (worktree in another repo)

## Tickets
sk-t9u.2. Start with `docket update sk-t9u.2 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: tests first, at the script's command-line seam, with real git in temporary repos and fake `hc`/`docket`/`gh` on PATH, as skills/dispatch/scripts/test_coordinator_start.py and test_go_state.py do.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 9a33fcf3f44a0cd567e3c0d84ff65de962808dd4: Standards, Spec, and Risk (a script that deletes or moves files in the main checkout must fail safe). Run axes in this session. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for the skill text: say the command, not the steps it replaces.

## Decisions already made
- skills/dispatch/scripts/launch.py with two subcommands, Python standard library only:
  - `prepare <ticket> --name <build> --branch <type/ticket-slug> [--also <ticket>...] [--worktree <path>] [--model <provider/model>]`: runs in the ticket repo's main checkout; refuses on a default-branch or detached worktree target, an existing live terminal labelled for the ticket, or a name already in use; creates the worktree (`git worktree add --no-track -b`) unless --worktree names an existing one; resolves brief and report paths with `docket doc path ... --next`; writes the brief from the template with Standing rules fully filled (coordinator address from $HC_TERMINAL_ID, worktree, branch, report path, ticket ids) and each task slot as a line `<<FILL: slot name>>`; writes the loop record. Prints the brief path.
  - `start <ticket>`: reads the loop record; refuses if the brief still contains `<<FILL:`; checks `docket capacity --json` and refuses unless the ticket is in `next` (running null = refuse, Herdr unreadable); runs the `hc run --bg --outlive-parent --name ... --cwd ... --label ticket=<id> --label herdr.space=<name> -- env DEVSERVE_OWNER=<name> pi --model <model> "Read <brief> and do what it says."`; waits up to 60 seconds for native state live and (working or turn >= 1); records address and startup evidence in the loop record; for each --also ticket runs `docket hold <id> --reason "Built in the same build as <primary>" --waits-on <primary>`. Exit 0 started; 2 refused; 1 started but startup unconfirmed (terminal left for diagnosis, never relaunched).
- The Standing rules text lives in one file, skills/dispatch/brief-template.md, which the script reads and SKILL.md points to in place of its inline copy. Add to that block the rules today's briefs grew: never route around a guard refusal; stop own test sessions with `hc kill` and list them; never run docket question/hold/release/go on the real repo from a build.
- Default model openai-codex/gpt-6.3-astra unless --model is given (the skill's billing text names the default: read it and use what it says if different; report a mismatch).
- No template engine, no config file.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/launch.py and its test, skills/dispatch/brief-template.md, skills/dispatch/SKILL.md (Prepare and brief and Launch: point at the command and the template file; keep the judgment text about what goes in each slot).
- Never start a real build from your tests: fake `hc`, `docket` and `pi` on PATH. One real check is allowed at the end: `prepare` and `start` against a scratch docket repo with a stand-in program (`sleep 300`) through the real `hc`, then `hc kill` it and list its address. Sibling builds running now, all touching skills/dispatch/: skills-syncmain (sk-t9u.1: scripts/sync-main.py, Close out text), skills-launch (sk-t9u.2: scripts/launch.py, Prepare/Launch text), skills-emptyboard (sk-t9u.5: scripts/go-state.py, Go queue text). Keep your SKILL.md edits to the sentences your ticket names; the coordinator resolves overlap at close-out.

## Done when
- Tests cover each refusal and the happy path, including the two-ticket hold and the unconfirmed-startup exit. Each seen failing first.
- The real scratch check's `hc get` output (name, labels, cwd, die_with_parent false) is quoted in the report.
- `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py` (token budget unchanged), `docket check` in /home/rpmessner/dev/utils/skills pass.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Include a `## Try it` block with the exact command the owner can run and what he should see. Then send the report path as specified above.
