# Brief: sk-4wr.1

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/handoffmodel on feat/sk-4wr.1-handoff-model. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `--tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-4wr.1`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-4wr.1 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-4wr.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-4wr.1/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-4wr.1 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-4wr.1/report.md, not inside this worktree. Then run `hc send t75 "[sk-4wr.1 report] ~/dev/utils/skills/builds/sk-4wr.1/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
An executable, tested model of the instruction handoff between the chat session and the coordinator loop, so the later tickets of epic sk-4wr build on rules shown to hold. No runtime behaviour changes.


## Read first
- AGENTS.md here and `~/dev/AGENTS.md` (Design preferences: state machine skeleton)
- `docket show sk-4wr.1` and `docket show sk-4wr` in the main checkout
- builds/sk-rep/plan.md: sections 1 and 2, "Proposed handoff" (the transition table and its diagram), the two sequence charts, and the three invariants under the diagram
- skills/principles: state-machine-skeleton reference
- skills/dispatch/scripts/launch.py near line 334: how this repo already writes a transition table as data


## Tickets
sk-4wr.1. Start with `docket update <id> --status in_progress` for each unclaimed ticket in ~/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the model's public `step(state, event) -> (state, effects)` function and at an exhaustive explorer over it.
- `principles` → state-machine-skeleton: a small table of states, events, guards and effects as data plus a pure `step` returning effects as data.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 408db5840077fcb735f4d3eabf02a51c5c7def43: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The owner chose the split with writer rule B, by source (builds/sk-rep/plan.md). Do not reopen it.
- Files: `skills/dispatch/scripts/handoff_model.py` and `test_handoff_model.py`. Standard library only, Python 3.9, starts under `python -I`.
- Model one instruction (states New, Pending, Acting, Paused, Done) plus the minimum environment needed for the invariants: duplicate and lost wakes, a crash between "record attempt" and "effect", a stop note arriving at any point, a second pull head appearing after an approval, both roles wanting the same ask.
- Check by exhaustive exploration of every interleaving up to a small bound (say so in the test), not by sampled cases. Invariants, each its own test that names it:
  1. A duplicate wake never repeats an effect.
  2. A pending stop never loses to a later start, send, push, merge or install.
  3. A merge never uses an approval given for another head.
  4. An interrupted write is reconciled (looked up) before any retry; no second ask is filed to recover it.
  5. The same decision wanted by both roles yields one ask record.
  6. A lost wake delays an instruction but never drops it (reconcile reaches it).
- For each invariant show the test can fail: one deliberately broken table variant in the tests that the explorer catches.
- Where the plan's table is ambiguous or an invariant fails as designed, do not patch silently: fix the table in the model, and list each difference from builds/sk-rep/plan.md in the report under "Design changes found", with the counterexample trace. The plan file itself is not edited.
- Siblings running now: sk-c7q (launch.py), sk-cj7 and sk-f20 (closeout.py). Touch none of those files.


## Scope and boundaries
- Allowed: the two new files; `test_isolated_imports.py` only if the model must be listed there. No SKILL.md, hook or other script changes. Nothing imports the model yet.
- Create no docket records. Start no sessions.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-4wr.1 devserve up`; otherwise use the launch owner handoffmodel. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-4wr.1/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The six invariant tests pass over the full bounded exploration, each with a broken-variant test that fails for the right reason; the report states the bound and the number of states explored.
- The report lists every design change found, or says none, with traces.
- `python3 scripts/check.py`, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, and the same under `uv run --python 3.9 --no-project` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
