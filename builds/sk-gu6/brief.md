# Brief: sk-gu6

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-approvalguard on feat/sk-gu6-approvals-guard. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-gu6 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-gu6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-gu6/report.md, not inside this worktree. Then run `hc send t75 "[sk-gu6 report] /home/rpmessner/dev/utils/skills/builds/sk-gu6/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
No pi session can create or change a pull request approval record: the pi guard refuses any write into docket's two approvals folders, by the edit and write tools and by shell commands, while reads still work.


## Read first
- AGENTS.md (the `pi/house-guard/` entry); `docket show sk-gu6` in the main checkout
- ~/dev/utils/docket/docs/specs/pull-approval.md (read only: where the record lives and who writes it)
- pi/house-guard/index.ts, check-file.py, test.ts, live.py
- The shared hooks the guard runs, read only: ~/.claude/hooks/block-dangerous-shell.sh, block-sensitive-commit.sh, docket-owner.py (they belong to dotfiles; do not edit them)


## Tickets
sk-gu6. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at the `check` functions exported by pi/house-guard/index.ts, through `node pi/house-guard/test.ts`, plus check-file.py's command line if the path rule lives there.
- `verify-before-claiming` with `python3 pi/house-guard/live.py` in a scratch repo.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against b79bd794e86026fdda2f88609f66b86539f40692: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Protected, recursively: (1) `<git common dir>/docket/approvals/` for the repo a path belongs to (shared by its worktrees; find it with `git rev-parse --git-common-dir` from the path's folder); (2) `$XDG_DATA_HOME/docket/approvals/`, default `~/.local/share/docket/approvals/`.
- Refuse: edit and write tool calls whose resolved target is inside either folder (resolve symlinks and `..`; a target that does not exist yet resolves through its nearest existing parent); creating either folder itself counts.
- Refuse shell commands that write there: redirects (`>`, `>>`), `tee`, `cp`, `mv`, `rm`, `mkdir`, `touch`, `ln`, `install`, `sed -i`, `git -C … ` tricks aside, and an interpreter one-liner that names the path. Parse with the same parser the shared hook uses where possible; when a command names a protected path and you cannot tell whether it writes, refuse. Reads (`cat`, `ls`, `jq` without redirect into the folder) pass.
- The refusal says: only the docket window writes approvals; the owner approves on docket's Pull requests tab.
- Fail closed if the check cannot run.
- Dotfiles owns the Claude Code hooks. Put the rule where the pi guard can enforce it on its own (check-file.py for tools, and a pi-side shell check), and write in the report the exact rule dotfiles should add to the shared hooks so both guards agree. If the shared hook later gains the rule, the pi-side check must not conflict with it.
- No change to docket or to ~/.claude/hooks.


## Scope and boundaries
- Allowed: pi/house-guard/index.ts, check-file.py, test.ts, live.py; AGENTS.md only if the house-guard entry needs one clause.
- Never write into a real approvals folder, in this repo or under ~/.local/share/docket; tests use scratch homes and scratch repos.
- Sibling build in this repo now: skills-designgate (sk-77y: dispatch scripts and skill text). No overlap expected.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-gu6 devserve up`; otherwise use the launch owner skills-approvalguard. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-gu6/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Done when
- `node pi/house-guard/test.ts`, failing first then passing: for each folder, write tool, edit tool, redirect, tee, mv, cp, rm, mkdir, a symlinked path into the folder, and a path reached from a linked worktree are refused; reading a file there passes; a normal write elsewhere in the repo passes.
- `python3 pi/house-guard/live.py` in a scratch repo shows a real pi write into the scratch repo's approvals folder refused, with the refusal text.
- `nice -n 19 node pi/house-guard/test.ts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.
- The report has a section "For dotfiles" with the exact rule for the Claude Code hooks.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
