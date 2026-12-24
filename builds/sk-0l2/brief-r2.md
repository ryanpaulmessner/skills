# Brief: sk-0l2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/fallback-keys on fix/sk-0l2-fallback-keys. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-0l2`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-0l2 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-0l2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-0l2/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-0l2/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-0l2 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-0l2/report-r2.md, not inside this worktree. Then run `hc send t2j7 "[sk-0l2 report] ~/dev/utils/skills/builds/sk-0l2/report-r2.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`launch.py fallback` actually switches a limited Pi build's model when run from a Herdr coordinator. Slash commands (`/model …`, `/bifrost pin`) reach Pi unwrapped, so Pi runs them as commands instead of sending them to the limited model as a prompt. `models.md`'s recipe for switching a model by hand uses the same method.


## This round

Review of c6ed096 found one Important issue.

1. **Important: `type_slash` types blind when it can't find the editor.**
   - The check is `if rules and (len(rules) < 2 or rules[-2] != rules[-1] - 1): raise`. When the screen has no `────` lines at all (a startup screen, a picker, a cleared or unexpected layout), `rules` is empty, the check is skipped, and the keys are typed anyway.
   - Make it fail closed: require at least two rules with nothing between the last pair. Otherwise refuse with `cannot verify empty Pi editor` and type nothing. That matches sk-0dz's `agy_editor_empty`.
   - Add a test with a screen that has no rule lines: `type_slash` refuses and no `hc keys` call is made.
   - Check against your scratch Pi session (`t2rt` or a new scratch one) that a normal idle or done Pi screen still passes.

Keep everything else. Re-record the same three gates with `closeout.py gate`, update `builds/sk-0l2/report.md` (a short "Round 2" section is enough) and send the path.

## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-0l2` in the main checkout (the dot-vu4 incident: `hc send` from a coordinator wraps the text as `<hc from=…>…</hc>`).
- `skills/dispatch/scripts/launch.py` `fallback` (~lines 1340–1395: `send()`, `wait_screen`, the `/model` and `/bifrost pin` sends, and the continuation).
- `skills/dispatch/scripts/model_fallback.py` (screen parsing, `refusal`).
- `skills/dispatch/models.md`: the in-place switch paragraph (`hc send <address> "/model <provider/model>"`).
- `hc send --help` (no raw option) and `hc keys --help`; `hc --skill`.


## Tickets
sk-0l2. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` through `test_launch.py` with fake `hc`:
- `fallback` on a limited Pi build delivers `/model <target>` and `/bifrost pin` without `hc send`. It types them with `hc keys` and then presses enter, after confirming the editor is empty.
- The continuation message still goes through `hc send`.
- If the editor isn't empty before typing, it refuses and types nothing.

Before you rely on key names, check them with a scratch Pi session (`hc run --bg --label ticket=sk-0l2 --label scratch=1 pi --model anthropic/claude-sonnet-5-5 …`, then `hc keys` into it): how `/`, space and `-` are named, and whether a multi-character argument types as text. Stop that session afterwards. Use `writing-for-agents` for the `models.md` edit. Live wording sessions are optional.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 4f8724c8b33551a6ec74d45a51ca65ed79dd0a66: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Fix this in skills with `hc keys`. If `hc keys` cannot type the characters needed, stop and send me a question: the alternative is a Herdr raw-send ticket, which Herdr owns.
- Prompts stay on `hc send`. Only slash commands go unwrapped.


## Scope and boundaries
Allowed: `launch.py` (fallback send path, plus a small shared helper for typing a slash command), `test_launch.py`, `models.md` (the in-place switch paragraph). Off limits: Herdr, `~/.claude/hooks/`, real `builds/*`, live build terminals. Sibling running: sk-0dz is in review and adds an Escape-then-send guard for agy builds in `launch.py` (`round`, `fallback`) and `model_fallback.py`. Keep your helper separate, and expect to merge with it.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-0l2 devserve up`; otherwise use the launch owner fallback-keys. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-0l2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The tests above pass. The report names the key names you verified in the scratch session.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0l2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/fallback-keys. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
