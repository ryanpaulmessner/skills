You are a build session in the skills repo (/Users/ryanmessner/dev/skills-worktrees/walkthrough, branch feat/walkthrough). A coordinator session (foreman-board) dispatched you and will read your output. Work autonomously; ask only when a decision is genuinely the user's.

## Goal
Build sk-f19: a `walkthrough` skill. A walkthrough file describes a feature step by step: what each step shows, what changed, what to do and what to see. A script plays it in a visible browser with a narration side panel (Back / Next), records it headless to a video while checking each step, and validates the file. The skill also tells a coordinator how to walk Ryan through the same file live in his Chrome with Claude in Chrome. Ryan uses this to test features he did not build and may not have context on, and to replay them later.

## Read first
- `AGENTS.md` and `README.md` in the skills repo; an existing skill with scripts and tests as a model, for example `skills/dispatch/` (scripts plus `test_*.py`) and `skills/devserve/`.
- `/Users/ryanmessner/dev/utils/skills/tickets/sk-f19.md` (the ticket lives in the main checkout).
- Spec `/Users/ryanmessner/dev/foreman/docs/specs/try-it.md`: decisions 13, 14 and 15, check 6a.
- The `writing-for-agents` skill before writing SKILL.md.

## Tickets
sk-f19 (files tracker, skills repo). The coordinator claimed it. Do not create or close tickets; report new work in your report.

## Skills
- `tdd` at these seams: the file shape check (`walkthrough check`: missing fields, empty steps, unknown action, absolute URL in `goto`); action parsing; `record` exit status and the failing step's name when a `check` selector is missing.
- `writing-for-agents` for SKILL.md.
- `verify-before-claiming` before writing the report.
- `code-review` on your own diff against cde86c36765a14d64b942aa1839020f955ad6551 before printing the marker: Standards and Spec (sk-f19). Run the axes one after another; spawn no subagents. Fix every Critical and Important finding.

## Decisions already made
- File shape (fixed; a parallel foreman build, fm-uo5.1, stores and shows the same shape, so do not add or rename fields): JSON with `intro` (string), `seed` (list of shell commands), `steps` (list), each step with `say`, `changed` (may be empty), `do` (list of action strings: `goto <path>`, `click <selector>`, `fill <selector> <text>`, `wait <selector>`), `see`, `check` (a selector). Paths are relative to `--url`.
- Commands: `walkthrough play <file> --url <base>`, `walkthrough record <file> --url <base> --out <dir>` (saves a `.webm`, prints its path, exits non-zero naming the step whose check is missing), `walkthrough check <file>`. Only localhost / 127.0.0.1 base URLs.
- Playwright is the browser driver. `npx playwright --version` resolves 1.65.0 on this machine; check how it is installed, and pick the runtime (Node script or Python) that needs no new global install. If a browser download or package install is needed, ask with a decision card first.
- The side panel is injected by the player (not part of the app): intro first, then per step `say`, `changed` (highlighted when not empty) and `see`, with Back, Next and a step counter. Next runs the step's `do`, then waits for `check`. The page stays usable; Ryan can click anywhere. It must stay readable on both light and dark pages.
- Live mode is instructions in SKILL.md for a coordinator using Claude in Chrome: new tab on the preview, intro in chat, one step at a time with what changed, do it, wait for Ryan before the next; only when Ryan asks; never on its own.
- How builders write a good file goes in SKILL.md: intro for someone who has not read the ticket; 3 to 8 steps; the main path and the most likely failure; selectors from DOM ids the code already has.
- Add the skill to `catalog.toml` the way other own skills are listed.

## Rules
- Write only in this worktree and in /Users/ryanmessner/dev/utils/skills/builds/sk-f19/. Do not touch the skills main checkout (other sessions have uncommitted work there), ~/.claude, ~/.agents, ~/.pi or any config.
- No commits, pushes, merges. No global installs without a card.
- **Stop processes by PID only.** Never `pkill -f`, `killall` or a pattern kill.
- For a test page, serve a static HTML file from /private/tmp/walkthrough-build/ with a small local HTTP server on a spare port; stop it by PID.

## Browser checks
Run `play` against your static test page and take screenshots of the panel at the intro and on a step with `changed` set, on a light page and a dark page, 1440x900. Run `record` once green (video saved) and once with a checked element removed (non-zero exit naming the step). Save screenshots, the video and command output under /Users/ryanmessner/dev/utils/skills/builds/sk-f19/evidence/; open every PNG.

## Build loop
Use the `foreman` skill's best-effort sender for `foreman progress sk-f19 "<milestone; next step>"` at milestones.
For a build-time question you cannot answer, run `foreman ask decision sk-f19 --question "<question>" --text $'What: …\nPart of: fm-uo5, Try it before push\nFrom: found while building sk-f19\nWhy now: …' --option "<A>" --option-detail "<A>=<what happens>" --option "<B>" --option-detail "<B>=<what happens>" --recommendation "<A>"` directly, then `foreman wait <id> --timeout 7200` in your shell. Resume only with `state: answered`.

## Done when
- Spec check 6a passes on the static page, with the output saved.
- Shape-check tests pass (`python3 -m unittest` or the repo's way for skill scripts), and the repo's own check (`python3 scripts/check.py` or what README names) passes.
- SKILL.md covers writing a file, play, record, check and live mode.

## Report back
Write /Users/ryanmessner/dev/utils/skills/builds/sk-f19/report.md: what changed, evidence, review findings per axis (fixed and left open), final gate output. Use the best-effort sender for `foreman report sk-f19 --path <report path>`. Then print WALKTHROUGH DONE alone on the last line.
