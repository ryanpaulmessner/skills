# Brief: sk-nda.2 — Interview rounds held outside chat go to docket as one question record

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-rounds on docs/sk-nda.2-question-rounds. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.2 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.2/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.2 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.2/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
tight-spec and grilling give the same rule: live in chat, one question at a time (tight-spec) or batched as grilling already does; when the owner is not in chat, a round of independent questions reaches him as one docket question, not one record per question.

## Read first
- skills/tight-spec/SKILL.md, skills/grilling/SKILL.md (find where each says how questions are asked), skills/writing-for-agents/SKILL.md
- `docket question new --help` (kinds: confirm, choice, multi, text) and `docket --skill` on questions
- `docket show sk-nda.2` and `docket show sk-os0` in /home/rpmessner/dev/utils/skills

## Tickets
sk-nda.2. Start with `docket update sk-nda.2 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: none: skill text.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config or hooks. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
- The owner's go mark on this ticket is the yes it asked for.
- 'Not in chat' needs an observable test an agent can apply; propose one from what the skills already know (for example: the session is a build or coordinator whose questions already go through `docket question new`). If you cannot find an observable predicate, ask the coordinator rather than inventing a vague one.
- A round of independent questions becomes one question of kind text whose ask numbers the questions and gives a recommendation for each; dependent questions still wait for their predecessors.
- One source of truth: state the rule in one of the two skills and point to it from the other.

## Scope and boundaries
- Allowed: skills/tight-spec/SKILL.md and skills/grilling/SKILL.md (and provenance comments if the skill is adapted or merged).
- Do not change the descriptions (always-on budget).
- Sibling builds running now: skills-guardtests (pi/house-guard), skills-gostate (dispatch, orient), skills-pstack (principles, diagnosing-bugs, tdd), skills-apps (devserve). No file overlap expected.

## Browser checks
None: no user-facing page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- The rule is stated once and pointed to once; `rg -n 'docket question' skills/tight-spec skills/grilling` shows it.
- Live interviews are unchanged in behaviour: quote the before and after lines.
- `python3 scripts/check.py` and `docket check` pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
