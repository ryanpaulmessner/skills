# Brief: sk-eqk — analyze-sessions: offer the weekly intervention report during skills upkeep

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-weekly on docs/sk-eqk-report-on-request. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-eqk question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-eqk/report.md, not inside this worktree. Then run `hc send t75 "[sk-eqk report] /home/rpmessner/dev/utils/skills/builds/sk-eqk/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
When the owner runs the weekly skills upkeep, he is asked once whether to run the intervention report; if yes, analyze-sessions runs its extract and report and writes where he says. Nothing runs on a schedule and nothing reads transcripts without that yes.

## Read first
- skills/skills-sync/SKILL.md (the weekly upkeep), skills/analyze-sessions/SKILL.md (the weekly intervention-report workflow), skills/writing-for-agents/SKILL.md
- `docket show sk-eqk` in /home/rpmessner/dev/utils/skills

## Tickets
sk-eqk. Start with `docket update sk-eqk --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: none: skill text.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config, public interfaces or anything every session loads. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
- Owner, 2026-12-13 (question sk-q-b67890e4ba1e6554): on request: a step in the weekly skills upkeep that asks whether to run it; the report goes where he says at run time. No timer, no cron, no automatic extract.
- The step asks one question (run it? and where should the report go?), and on no does nothing. It never applies fixes; proposals only, as analyze-sessions already says.
- The old default output path under ~/dev/work is stale: do not hardcode a destination; if analyze-sessions hardcodes one, make it the answer to the question.
- Check the catalog mode of both skills first: an adopted skill is byte-identical to upstream and must not be edited; if skills-sync or analyze-sessions is adopted, stop and ask the coordinator.
- Do not run the extract yourself: it reads the owner's private transcripts.

## Scope and boundaries
- Allowed: skills/skills-sync/SKILL.md and skills/analyze-sessions/SKILL.md. Do not change descriptions (always-on budget).
- Builds running in this repo now, each in its own worktree: skills-guardtests (sk-bw6: pi/house-guard), skills-gostate (sk-hvo: go-state.py and the 'Marks the queue hides' paragraph of dispatch, one sentence of orient), skills-pstack (sk-2f2.1: principles, diagnosing-bugs, tdd), skills-rounds (sk-nda.2: tight-spec, one line of flow), skills-apps (sk-9ro.5: devserve), and the two launched with you: skills-rename (sk-nda.1: renames the foreman skill to tickets and edits foreman mentions across most skills) and skills-coordstart (sk-d3m: dispatch). Overlap is expected and is resolved by the coordinator at close-out: keep your edits tight to what your ticket needs so merges stay small.

## Browser checks
None: no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- The upkeep skill has the step as a conditional with an observable trigger (the weekly upkeep run), and analyze-sessions takes the destination from the answer; quote the before and after lines.
- No schedule exists: `git ls-files '*timer*' '*weekly*'` is unchanged.
- `python3 scripts/check.py` and `docket check` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
