# Brief: sk-u5k

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t2j7. Read `hc --skill` before driving terminals.
- Work only in ~/dev/utils/u5k-fork-spec on docs/sk-u5k-fork-spec. One writer per worktree. Start no child agents unless this brief explicitly authorizes them. Authorized without asking: the fresh test sessions this brief requires, as read-only interactive pi (`hc run --bg`, `pi --model anthropic/claude-haiku-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`) labelled `scratch=1` and `ticket=sk-u5k`, at most five at a time. No other child sessions.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working. Use the Done when command for the final gates.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout ~/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-u5k --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- Stop only processes you started, by the PID you recorded when starting them. Never `pkill -f`, `killall` or a name pattern: it can kill another session's gate run.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t2j7 "[sk-u5k question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views at ~/dev/utils/skills/builds/sk-u5k/evidence/design-pack.md (and any extra views under ~/dev/utils/skills/builds/sk-u5k/evidence/) and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t2j7 "[sk-u5k images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to ~/dev/utils/skills/builds/sk-u5k/report.md, not inside this worktree. Then run `hc send t2j7 "[sk-u5k report] ~/dev/utils/skills/builds/sk-u5k/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The foreman fork's factory spec, its design pack and its Herdr comparison are in skills as reference documents, scrubbed for a public repo, each noting its source commit. They become inputs to the phase-2 runner spec (sk-xr6.7).


## Read first
- `docket show sk-u5k` in the main checkout.
- The three source files, copied read-only from the fork at commit daf21dadaf61bcf6b5b4b0bbb5d58c460ef17431 (2026-12-10). Read them here, not from the fork:
  - `/tmp/claude-1000/s/131124438247/scratchpad/fork/docs/specs/open-factory-spec.md`
  - `/tmp/claude-1000/s/131124438247/scratchpad/fork/docs/specs/open-factory-spec.design.md`
  - `/tmp/claude-1000/s/131124438247/scratchpad/fork/notes/2026-12-02-research-herdr-comparison.md`
- `docs/specs/factory.md` (skills' own factory spec), for where the copies sit beside it.


## Tickets
sk-u5k. The coordinator has claimed the tickets. Do not change ticket status.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
No code. `verify-before-claiming`: grep the copies for every scrub term below and paste the empty result in the report.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against a11e6c2abd20ede26b9fb51e6b3e1d810fb9b04d: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings before the final gate.

## Decisions already made
- Copy into `docs/specs/foreman-fork/` (`open-factory-spec.md`, `open-factory-spec.design.md`, `herdr-comparison.md`). Add a two-line header to each: "Copied from the foreman fork at daf21da (2026-12-10) for reference; not a skills spec. Work names removed." Keep the text otherwise as written; this is a record, not a rewrite.
- Scrub, and list each replacement in the report:
  - `brand-cms` (3 times in the spec): a private work repo. Replace with "a repository with no forge". Never name it.
  - The claude.ai artifact URL (a private link): replace with "the gap analysis page (not published)".
  - `/private/tmp/...` scratch paths and any `/Users/...` path: replace with "a scratch folder".
  - Any other work project name, work account name or internal host you find: replace generically and list it.
- The TLA+ model files (`Stage.tla`, `Stage.cfg`) were only ever in a scratch folder and are not in the fork. Say so in the design pack header; don't recreate them.
- Add one line to sk-xr6.7's inputs? No: the coordinator adds the link on the ticket. Don't touch tickets.


## Scope and boundaries
Allowed: `docs/specs/foreman-fork/` (new).

Off limits:
- The fork itself, the source copies in /tmp, `docs/specs/factory*.md`, tickets.
- Running siblings: sk-oc9, sk-ujc, sk-uxi, sk-vpo (`skills/dispatch/`, `factory/`). No overlap.
- Keep the owner's name and email, account names and private repo names out. The repo is public.


## Browser checks
None.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-u5k devserve up`; otherwise use the launch owner u5k-fork-spec. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-u5k/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- The three files are in `docs/specs/foreman-fork/` with headers. `rg -n -i "brand|claude.ai/artifact|/private/tmp|/Users/|ryanpaul"` over that folder prints nothing.
- Gates:
  - `python3 scripts/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-u5k --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/u5k-fork-spec. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.

## Report back
Write one file at the standing-rules report path:
- Coordinator marked this brief `Small` under Done when: use the `pr` skill’s format only (Summary, Evidence, Merge Danger), then append `## Review notes` with findings per axis and anything unverified. The coordinator creates `pr.md`.
- Otherwise: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output.

For either format, include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
