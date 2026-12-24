# Brief: sk-i4k.2

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/i4k2-skillopt-spec on docs/sk-i4k.2-skillopt-spec. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-i4k.2`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-i4k.2 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-i4k.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-i4k.2/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-i4k.2/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-i4k.2 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-i4k.2/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-i4k.2 report] ~/dev/utils/skills/builds/sk-i4k.2/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
A draft spec, ready for the owner to approve, for the first SkillOpt experiment on one house skill: the skill, the scoring data, the harness and account, the spend ceiling, and what result means go or no-go. It has a design pack beside it. No build tickets, installs or paid runs.


## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-i4k.2` and `docket show sk-i4k` in the main checkout.
- `research/skillopt.md`, especially `## Refresh 2026-12-19 (sk-i4k.1)` (merged in PR 201). Its verdict: code-review first, 12 seeded fixtures (4 train / 4 selection / 4 test), `codex_exec` on Codex subscription quota, no API spend. Blockers: scorer and fixtures, a hook proof inside the Codex runner, and measured quota per episode.
- `docs/specs/factory.md` and `docs/specs/factory.design.md`, as an example of a spec and pack in this repo.
- The `tight-spec` and `design-pack` skills (`skills/tight-spec/SKILL.md`, `skills/design-pack/SKILL.md`).
- `skills/code-review/SKILL.md` and its catalog entry (`mode = merge`).
- Accounts: `docket show sk-0kq.3`.


## Tickets
sk-i4k.2. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
`tight-spec` for the spec, written as decisions plus acceptance checks. `design-pack` for the views: data (fixtures, labels, scores), state (experiment run states: prepare → baseline → optimize → evaluate → decide) and flow (who runs what, where hooks apply). You can't ask the owner directly. Put each open decision under a **Decisions for the owner** heading, with options and a recommendation. The coordinator turns those into docket questions.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 206fc0d7bed431632d413761089d6b5f85b01d26: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- The scope is one skill and one manual run. Nightly Sleep is out.
- The result re-enters only as a reviewed body diff to SKILL.md through check.py, with merge provenance kept. It's never auto-applied.
- Any paid run, and any run that spends quota, needs the owner's separate approval after the spec is approved.
- Leave the follow-ups (wider adoption, run strategies, scheduling) as a "Later" list. Don't spec them.


## Scope and boundaries
Allowed: `docs/specs/skillopt-first-experiment.md` and `docs/specs/skillopt-first-experiment.design.md`.

Off limits:
- `skills/`, `catalog.toml`, `research/`, `factory/` and `pi/`.
- Installs, model calls and ticket changes.
- Running builds: sk-d4n (`pi/house-guard`) and sk-sij (`launch.py`).
- Keep the owner's name, email and private repo names out.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-i4k.2 devserve up`; otherwise use the launch owner i4k2-skillopt-spec. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-i4k.2/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The spec states the skill, dataset, scorer, harness, account, spend ceiling and stop rule, and a go/no-go rule with numbers. It lists Decisions for the owner and has acceptance checks.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-i4k.2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/i4k2-skillopt-spec. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
