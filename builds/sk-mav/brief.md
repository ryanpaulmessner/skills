# Brief: sk-mav

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/agy-harness on feat/sk-mav-agy-harness. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-mav`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-mav --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-mav question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under ~/dev/utils/skills/builds/sk-mav/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-mav images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-mav/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-mav report] ~/dev/utils/skills/builds/sk-mav/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
New build sessions can start in agy (`/usr/sbin/agy`) on Neon with `--dangerously-skip-permissions` instead of Pi, until Neon hits its usage limit; then new launches go back to Pi with the current default model. Coordinators keep reading, steering and closing out an agy build exactly as they do a Pi build. Running builds stay where they are.


## Read first
- `~/dev/utils/skills/CLAUDE.md` and `skills/dispatch/SKILL.md`; `docket show sk-mav` in the main checkout (the For you, Touches and How to check sections are the spec).
- `skills/dispatch/models.md` and `skills/dispatch/scripts/model_fallback.py` (sk-vce, merged today as PR 166: the fallback list, limit marks, `launch.py fallback` and `reset-limit`). The agy harness belongs in that list as a harness and model pair, not on a separate path.
- `skills/dispatch/scripts/launch.py`: `default_model()` and `launch_model()`, `prepare`, `start` (the `hc run` command that starts `pi` with the brief), `restart` and `fallback`; `skills/dispatch/brief-template.md` line 1 (`Default model:`) and its Standing rules (the read-only test sessions use `pi --model {model}`).
- `skills/dispatch/scripts/loop_record.py` (record fields; `Switch model:` lines).
- Readers of a live build: `skills/dispatch/scripts/go-state.py`, `~/.claude/hooks/stalled-go.py`, `skills/orient/SKILL.md`, and `hc --skill` for native status and `hc wait`.
- `pi/house-guard/` (how Pi runs the `~/.claude/hooks/` checks) and `agy --help`. The agy model id for Neon is unverified; Pi's is `google-ai-ultra/gemini-4-neon`.


## Tickets
sk-mav. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tdd` at the `launch.py` seam through `test_launch.py`, plus `test_model_fallback` style tests for the list: the launch command for an agy entry is `agy --model <id> --dangerously-skip-permissions` with the brief as the first interactive message (never `-p`); a Neon limit mark makes the next launch pick Pi with the default; the loop record names the harness as well as the model. Use `diagnosing-bugs`-style probes, not guesses, for agy behaviour: run it and read what hc reports. Use `writing-for-agents` for any skill-text change.

You may start throwaway agy sessions with `hc run --bg` labelled `scratch=1` and `ticket=sk-mav`, only in a scratch Git repo under `/tmp` whose only remote is a local bare repo, to verify status, first-message delivery, `hc wait` and the guard. Close each when done.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against c9ca6106aa5407a1a1c1c99db5d65f9ed954a008: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Harness choice is part of the fallback list entry (harness + model); no separate agy path or flag.
- Interactive agy only, never `-p`/`--print`. Coordinators and owner chats stay in Claude Code; the Opus and Fable rules for complex slices and stuck reviews are unchanged.
- Guards are not decided. First find out whether agy can run the `~/.claude/hooks/` checks (a hook or extension mechanism, or a wrapper). If it can, wire them in and prove a bare `rm` and a push to main are refused in the scratch repo. If it cannot, stop and send the coordinator a question with what you found and the options; do not make agy the default without the owner's answer.
- Do not change the host default model file or Pi's settings on this machine; tests use temporary state dirs.


## Scope and boundaries
Allowed: `skills/dispatch/` (scripts, tests, `models.md`, `launch.md`, `brief-template.md`), `skills/orient/SKILL.md` only if agy needs a reading change there, `pi/house-guard/` only if a shared guard entry point is needed, and `~/.claude/hooks/` changes only through the coordinator (report them; do not edit files outside the worktree). Off limits: real `builds/*` files, live builds and their terminals, `docket` source. No sibling builds are running in this repo.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-mav devserve up`; otherwise use the launch owner agy-harness. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-mav/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- With fakes: an agy entry produces the agy command; a Neon limit error makes the next launch use Pi with the default; the loop records harness and model. Existing Pi launch, restart and fallback tests still pass.
- In a real scratch agy terminal: hc shows its status through a full turn (working → done), `hc wait` returns, the brief arrives as the first message, and a bare `rm` and a push to main are refused (or the open guard question was sent instead, with evidence).
- `go-state.py`, `stalled-go.py` and orient read an agy build correctly, or the report lists what does not and why.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mav --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/agy-harness. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
