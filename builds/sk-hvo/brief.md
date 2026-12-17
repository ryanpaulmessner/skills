# Brief: sk-hvo — go-state.py: drop the stale-claim half once docket reports stale claims itself

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-gostate on chore/sk-hvo-trim-go-state. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-hvo question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-hvo/report.md, not inside this worktree. Then run `hc send t75 "[sk-hvo report] /home/rpmessner/dev/utils/skills/builds/sk-hvo/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The skills rely on docket itself for stale claims, and keep only what docket deliberately does not do: reporting a go mark that sits on a blocked or deferred ticket.

## Read first
- `docket show sk-hvo` and `docket show sk-ol2` in /home/rpmessner/dev/utils/skills
- skills/dispatch/scripts/go-state.py and test_go_state.py; the 'Marks the queue hides' paragraph in skills/dispatch/SKILL.md; step 3 (Frontier) in skills/orient/SKILL.md
- `docket --skill`, `docket ready --help`, `docket check --help`, `docket go --help`: the installed docket is newer than when go-state.py was written

## Tickets
sk-hvo. Start with `docket update sk-hvo --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: skills/dispatch/scripts/test_go_state.py, plus a scratch-repo probe with the real docket.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config or hooks. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
- Probe, do not assume. In a scratch git repo (docket init with a throwaway prefix, under /tmp), establish with the installed docket: (a) does an in_progress ticket with no live labelled terminal appear in `docket ready --go --json` with a stale_claim field, and does `docket check` warn 'claimed, nothing running'; (b) does `docket ls --json` still carry a per-ticket go mark now that marks live in <git common dir>/docket/go/; (c) is a go mark on a blocked or deferred ticket still absent from `ready --go`. You cannot set go marks (owner only): for (b) and (c) read how the real repo behaves (in {M}: sk-9ro.3 is go-marked and blocked by sk-9ro.5; `ls .git/docket/go` lists marked ids) without changing anything there.
- If (a) holds: remove stale_claims from go-state.py and its tests, and reword dispatch and orient to use docket's own stale_claim field and check warning. Keep the rule that the coordinator resets a stale claim itself and never asks the owner to.
- Keep go_outside_queue, reading marks whichever way (b) shows is correct. If a go-marked ticket can still carry a legacy `go:` line in its file (sk-9ro.3 does), handle both.
- If (a) does not hold, change nothing in that half and report what you saw.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/go-state.py, test_go_state.py, skills/dispatch/SKILL.md (that paragraph only), skills/orient/SKILL.md (that sentence only).
- Never run `docket go`, `docket build-limit` or any command with `--owner`. Never edit tickets in the real repo except the status claim the brief tells you to make.
- Sibling builds running now: skills-guardtests (pi/house-guard), skills-pstack (principles, diagnosing-bugs, tdd), skills-rounds (tight-spec, grilling), skills-apps (devserve). No file overlap expected.

## Browser checks
None: no user-facing page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- The report states the result of probes (a), (b), (c) with command output.
- `python3 -m unittest discover -s skills/dispatch/scripts` passes; the incident case from sk-ol2 is still caught, now by docket (show `docket ready --go --json` output from the scratch repo) or by the script if (a) failed.
- A go mark on a blocked ticket is still reported: `python3 skills/dispatch/scripts/go-state.py` run in /home/rpmessner/dev/utils/skills lists sk-9ro.3 under go_outside_queue (read-only run).
- `python3 scripts/check.py` and `docket check` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
