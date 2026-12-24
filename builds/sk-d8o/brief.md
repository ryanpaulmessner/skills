# Brief: sk-d8o

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/statechart-check on fix/sk-d8o-statechart-check. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-d8o`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-d8o --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-d8o question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-d8o/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-d8o/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-d8o images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-d8o/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-d8o report] ~/dev/utils/skills/builds/sk-d8o/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A design pack's state-machine check no longer stalls each spec on an owner step. Either design-pack runs the model check itself and shows the result in the pack, or, if the owner is truly needed, exactly one step is filed per spec.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-d8o` in the main checkout. Live example: step sk-s-e0e662015cca9b4d on sk-xr6 ("Run /statechart on the factory stage graph", filed by docket-chat).
- `skills/statechart/SKILL.md`: front matter has `disable-model-invocation: true`, which is why only the owner can invoke it. Read the rest too: how it runs a TLA+ model check (`scripts/`, the toolchain note under Run), its "In the house planning flow" section, and `references/`.
- `skills/design-pack/SKILL.md`: where it requires `/statechart` for every proposed machine.
- `catalog.toml` (statechart is `adapt` from pstack; its provenance comment lists the edits) and the repo rule that adapted skills carry a provenance comment listing every edit.
- `skills/principles` → state-machine-skeleton, for context.


## Tickets
sk-d8o. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
First decide which of these holds:
- **(a)** The model check is a script the agent can run (TLA+ toolchain present on this host?). Then design-pack runs that script directly and embeds the report. `statechart` stays owner-invoked for interactive use, or its `disable-model-invocation` is dropped if nothing about it needs the owner.
- **(b)** It truly needs the owner. Then design-pack files one `ask.py step` per spec covering all machines.

Test the wording with `writing-for-agents` live Pi sessions (`pi --model anthropic/claude-sonnet-5-5 …`, `hc run --bg --label ticket=sk-d8o --label scratch=1`, at most five at a time, each stopped with `hc kill`). Scenario: a design pack with two proposed machines.
- Before: count the owner steps it asks for.
- After: with (a), it runs the check itself. With (b), it files exactly one step.

If you add or change a script, write tests for it.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 630605149038523739633e86d342b0a48ac7ba73: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Prefer (a) when the check runs without a person. The owner still reviews the pack.
- Update the provenance comment if `statechart`'s adapted text changes, and keep `catalog.toml` consistent (`scripts/check.py`).


## Scope and boundaries
Allowed: `skills/design-pack/SKILL.md`, `skills/statechart/SKILL.md` (front matter, Run and house-flow sections, provenance comment), scripts under `skills/statechart/scripts` and their tests. Off limits: `tight-spec` and `to-tickets` (sk-8uy is changing them), dispatch, docket, sources in `~/dev/utils/skill-sources/`. Siblings: sk-8uy (tight-spec/to-tickets), and dispatch-script builds sk-z5v, sk-flt, sk-vat and sk-j54.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-d8o devserve up`; otherwise use the launch owner statechart-check. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-d8o/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The report says which of (a) or (b) holds and why, with evidence: a model check run by the agent, or the reason it can't. Live sessions show the change.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-d8o --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/statechart-check. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
