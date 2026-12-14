# Brief: sk-nda.3 — Rename the preview-owner variable FOREMAN_SESSION

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-ownervar on refactor/sk-nda.3-preview-owner-var. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-nda.3 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nda.3/report.md, not inside this worktree. Then run `hc send t75 "[sk-nda.3 report] /home/rpmessner/dev/utils/skills/builds/sk-nda.3/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The variable that names a devserve preview's owner is called `DEVSERVE_OWNER`. devserve still honours `FOREMAN_SESSION` so that builds and previews already running, and briefs already written, keep working; the new name wins when both are set.

## Read first
- AGENTS.md; `docket show sk-nda.3` in /home/rpmessner/dev/utils/skills
- skills/devserve/scripts/devserve (line ~432: `owner=os.environ.get('FOREMAN_SESSION') or getpass.getuser()`), skills/devserve/SKILL.md and configuration.md, the devserve tests
- skills/dispatch/SKILL.md (the brief template's Browser checks slot, the Launch command and the two paragraphs after it), skills/dispatch/scripts/test_try_it_brief.py
- `rg -n FOREMAN_SESSION skills pi scripts README.md` for every use

## Tickets
sk-nda.3. Start with `docket update sk-nda.3 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: a failing unit test first for owner resolution (new only, old only, both set, neither set), at the seam the devserve unit tests already use.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 7592fbb13b1ec082ae98df910928f65d68b07e3d: Standards, Spec, and Risk (an environment variable is an interface running sessions use). Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for the skill text.

## Decisions already made
- The new name is `DEVSERVE_OWNER` (coordinator's choice; the owner asked only that the rename be its own ticket). If you find a strong reason against the name, ask before building.
- Precedence: DEVSERVE_OWNER, then FOREMAN_SESSION, then the OS user name. An empty value counts as unset.
- All skill text, the dispatch launch command and brief template, and tests use the new name. The old name appears only in devserve's fallback read, its test, and one sentence in the devserve skill saying it is still accepted.
- A live preview owned by try-it-sk-9ro.5 is running on this machine right now (unit devserve-we_go_next-..., port 4120), started with the old variable. Do not stop, restart or touch it; `devserve ls --json` must still show it with the same owner after your change.
- Other builds were launched with `env FOREMAN_SESSION=<name>`; nothing you do may change how their previews are owned.

## Scope and boundaries
- Allowed: skills/devserve/, skills/dispatch/ (the lines that name the variable, and test_try_it_brief.py), README.md if it names the variable.
- A sibling build, skills-coordstart (sk-d3m), has just reported with changes to skills/dispatch/SKILL.md ('Wake-ups') and a new script; the coordinator resolves overlap at close-out. Keep your dispatch edits to the lines that name the variable.
- The real-service suite creates only devserve_test* units and databases and its own tmux socket; never touch anything else.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- Unit test for the four cases fails before and passes after.
- `rg -n FOREMAN_SESSION skills pi scripts README.md` shows only the fallback read, its test and the one sentence; output in the report.
- `python3 -m unittest discover -s skills/devserve/scripts`, the same with `DEVSERVE_INTEGRATION=1` (expect OK), `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py`, `docket check` in /home/rpmessner/dev/utils/skills all pass.
- `devserve ls --json` (installed command, real configuration) before and after your work shows the try-it-sk-9ro.5 preview unchanged.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Then send the report path as specified above.
