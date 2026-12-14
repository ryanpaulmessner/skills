# Brief: sk-bw6 — house-guard tests: cover the push hook's ticket-id branch rule

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-guardtests on test/sk-bw6-branch-rule-tests. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-bw6 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-bw6/report.md, not inside this worktree. Then run `hc send t75 "[sk-bw6 report] /home/rpmessner/dev/utils/skills/builds/sk-bw6/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
pi/house-guard/test.ts proves that pi enforces the push hook's ticket-id branch rule: the four cases in the ticket run through the real hook entry point and pass, and the whole file still prints 'all ok'.

## Read first
- AGENTS.md (the pi/house-guard paragraph), pi/house-guard/index.ts and test.ts (how existing cases build fixture repos and call the hooks)
- ~/.claude/hooks/block-dangerous-shell.sh and ~/.claude/hooks/branch-ticket.py (read only; they live in the dotfiles repo, which another coordinator owns)
- `docket show sk-bw6` in /home/rpmessner/dev/utils/skills

## Tickets
sk-bw6. Start with `docket update sk-bw6 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: the test file itself is the deliverable: for each new case, first show it fails when the expectation is inverted or the hook call is stubbed out, so a case cannot pass vacuously.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config or hooks. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
- Do not edit anything under ~/.claude/hooks or ~/dev/dotfiles. If the hook behaves differently from the ticket's four cases, report the difference with output; do not bend the test to match.
- The older '32 failures' baseline is gone: on 2026-12-13 `node pi/house-guard/test.ts` prints 'all ok' on main.

## Scope and boundaries
- Allowed: pi/house-guard/test.ts (and a fixture helper beside it if needed).
- Fixture repos are created under a temp directory, each with its own docket.toml and prefix; never push anywhere real (use a local bare repo as the remote if a remote is needed).
- Sibling builds running in this repo now: skills-gostate (sk-hvo: skills/dispatch, skills/orient), skills-pstack (sk-2f2.1: principles, diagnosing-bugs, tdd), skills-rounds (sk-nda.2: tight-spec, grilling), skills-apps (sk-9ro.5: devserve). No file overlap expected.

## Browser checks
None: no user-facing page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- Four new cases: in a docket repo fixture, pushing a branch with no ticket id is refused; a branch carrying another repo's id prefix is refused; a branch carrying the repo's own id is allowed; the pr-assets branch is allowed.
- `node pi/house-guard/test.ts` exits 0 and prints 'all ok', run twice.
- For each new case, the report shows the output of the vacuity check.
- `python3 scripts/check.py` and `docket check` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
