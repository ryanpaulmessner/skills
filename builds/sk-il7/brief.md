# Brief: sk-il7

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-roundbase on fix/sk-il7-design-round-base. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Run one heavy command at a time (full suites, compiles, bundlers) under `nice -n 19`. Cap parallel jobs at about a quarter of the machine’s cores using the stack’s settings (e.g. `CARGO_BUILD_JOBS`, `RUST_TEST_THREADS`, `mix test --max-cases`, `-j`). Run focused tests while working, then the full gate once at the end.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units. Never run `docket question`, `docket hold`, `docket release` or `docket go` on the real repo from a build. Use a scratch repo for probes.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Start every terminal with `hc run --label ticket=sk-il7 --label scratch=1` so retire can find it in any space.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator: stop your own test sessions with `hc kill`, one plain command per line, and list their addresses in the report. Send only to your coordinator or your own authorized children.
- If a guard refuses a command, read the refusal. If it states the accepted form, use that form; otherwise do not route around it in any form, and report the exact command and refusal. Run `git commit` as its own command with `git -C <literal path>`, never chained after `cd` or other commands.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-il7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. Silence is not an answer.
- For `Design round: mockups only`, produce only `design-pack` views under /home/rpmessner/dev/utils/skills/builds/sk-il7/ and throwaway prototype commits on this branch. Leave separate PNGs for every option in this worktree’s `.pi/design/TICKET/NAME/FILE.png`. Run `hc send t75 "[sk-il7 images] <folder and proposed option/change names>"` for the coordinator to publish images only. Wait for the `pr-assets` commit. Report the folder, option → change mapping and each pinned URL on its own `Image: https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` line in evidence order. No product build or Try it.
- If work would change what a user sees beyond the Design section, stop. Send the coordinator a question describing what would change. The coordinator marks the ticket and re-asks. Do not build it or change labels to bypass review.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-il7/report.md, not inside this worktree. Then run `hc send t75 "[sk-il7 report] /home/rpmessner/dev/utils/skills/builds/sk-il7/report.md"`.
- If a report or question send is refused or fails, stay in this turn. Retry the same plain `hc send` every 3 minutes until delivered or 20 retries (one hour). Check `hc read` first if delivery is uncertain. Never use `--force`: it can answer the coordinator's dialog.
- After an hour of failed retries, stop and report the blocker locally with the retained report path or question.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
`closeout.py retire <ticket> --design-round` retires a design round whose prototype was based on an unmerged branch that origin has, while still refusing to delete a branch that holds work existing nowhere else.


## Read first
- AGENTS.md; `docket show sk-il7` in the main checkout (body and the note with the real case's exact git shape)
- skills/dispatch/scripts/closeout.py: `check_retire` (the `a.mockups` branch with the two merge-base checks and 'unsafe design round base'), `verify_images`, `remove_branch` and the retirement retry pinning (`retiring_tip`), `--discard-design-branch`
- skills/dispatch/scripts/test_closeout.py: the design-round tests (`-k round`), especially `test_round_to_publish` and `test_round_retire_cannot_delete_reused_branch`, which use real git worktrees and a bare origin
- skills/dispatch/launch.md (Design round bullet) and closeout.md step 3
- builds/sk-0ji/report.md (why the checks exist)


## Tickets
sk-il7. Start with `docket update <id> --status in_progress` for each unclaimed ticket in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` at closeout.py's command line, with real git (worktrees and a bare origin) as the existing round tests do; fakes only for docket, hc and gh.
- `diagnosing-bugs` first: reproduce the refusal with the real case's shape in a test before changing the check.

- `verify-before-claiming` before writing the report.
- `code-review` on your diff against b505d5310d986a12039ec4a20b1ba60302453363: Standards then Spec (the tickets above), plus Risk for persistence, wire formats, public APIs, shared config or concurrency. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- The rule: the recorded base must still be an ancestor of the prototype tip (unchanged). In place of "base is an ancestor of the main checkout's HEAD", require that deleting the prototype branch loses nothing but the round's own work: every commit reachable from the prototype tip is either (a) reachable from the default branch or from some `refs/remotes/origin/*` ref other than the prototype's own remote branch, or (b) a commit made in the round, meaning it is a descendant of the recorded base and not such a reachable commit. Round commits may be deleted. A merge commit made in the round is a round commit; its other parents must satisfy (a).
- Refuse, naming up to three commits, when a commit that is neither (a) nor a descendant of the base is reachable from the tip (work that exists nowhere else and was not made in the round). Also refuse when the base itself is not reachable from the default branch or any origin ref: then nobody can tell round work from other work. `--discard-design-branch` does NOT override these two refusals (it only skips the image proof, as today); say so in the message and tell the coordinator to push the base branch or ask.
- Use origin's refs as they are locally after `git fetch origin` (the check may fetch; if the fetch fails, refuse).
- Move nothing else: the image proof, the retry pinning and the compare-delete of the branch stay as they are.
- launch.md Design round bullet: "Prepare a fresh throwaway branch from main" becomes: from main, or from a branch on origin when the mockups must show unmerged work (name it in the brief); the build may merge other origin branches in.
- The real case to reproduce exactly in a test: worktree created from `origin/<look-branch>` tip (not an ancestor of the default branch), prepared, then a second origin branch merged in by a local merge commit, then prototype commits; expected: retires without `--discard-design-branch`.


## Scope and boundaries
- Allowed: skills/dispatch/scripts/closeout.py (the design-round part of `check_retire` and helpers it needs), test_closeout.py, skills/dispatch/launch.md (that one bullet), closeout.md step 3 only if its wording contradicts the new rule.
- Sibling changes in this repo now: skills-goqueue (sk-10a) edits skills/dispatch/SKILL.md and adds go-queue.md; the coordinator's open pull request 92 edits launch.md's Skills bullet and brief-template.md. Stay off those lines; expect a small merge with main before your final report.
- Never touch the real docket worktree ../docket-designround or anything in ~/dev/utils/docket.


## Browser checks
None for this ticket; the lines below do not apply.

For a registered app, use `devserve`. It finds the app folder from anywhere in the worktree. If it lists several apps, choose the one under test. For user-facing work, start from this worktree with `DEVSERVE_OWNER=try-it-sk-il7 devserve up`; otherwise use the launch owner skills-roundbase. Confirm `devserve ls --json` shows this worktree and owner; report unit, URL, database and browser evidence. Report startup or ownership failure rather than improvising a server. For user-facing work, use `walkthrough` to write `builds/sk-il7/walkthrough.json`, seed this preview and run `walkthrough record` against it. Leave the preview running for coordinator close-out; screenshots remain required.
For an unregistered app, use separate ports and a database unique to this worktree. Registration needs operator approval.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains; a table without its executor is not a stopping point. A partial report must say partial.

## Design
None: nothing a user sees changes.


## Done when
- Tests, failing first, real git: the exact real-case shape retires; a round based on main still retires; a base that exists on no origin ref is refused, with and without `--discard-design-branch`; a prototype that merged in a local-only branch (commits on no origin ref, not descended from the base) is refused and names a commit; an origin fetch failure refuses; existing round tests unchanged.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in the main checkout pass.
- The report states the rule in three lines for the docket coordinator, under a heading "For docket".

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s) if any, and final gate output. Include a `## Try it` block for user-facing work: preview unit, owner and URL; walkthrough JSON path; seed commands with preview database settings; recording command, result and video path. Then send the report path as specified above.
