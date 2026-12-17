# Brief: sk-d3m — One command starts a repo's coordinator, and the skills say what each docket wake-up line means

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-coordstart on feat/sk-d3m-coordinator-start. One writer per worktree. Start no child agents unless this brief explicitly authorizes them.
- Never push, open a PR or merge. Commit policy: granular commits authorized here. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills. Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator or your own authorized children.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-d3m question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-d3m/report.md, not inside this worktree. Then run `hc send t75 "[sk-d3m report] /home/rpmessner/dev/utils/skills/builds/sk-d3m/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
The owner runs one command in (or naming) a repo and gets a labelled, named coordinator that orients and acts on the go queue without further input; and a fresh coordinator knows from the dispatch skill alone what to do on each line docket sends.

## Read first
- AGENTS.md; skills/dispatch/SKILL.md (all of it, especially 'Dispatch from ready' and 'Wake-ups'); skills/orient/SKILL.md
- `hc --skill`, `herdr-app --skill`, `herdr-app commands`, `hc run --help`, `hc label --help`
- `docket --skill` (wake-ups, capacity, questions)
- `docket show sk-d3m` in /home/rpmessner/dev/utils/skills
- How devserve is linked into ~/.local/bin: skills/devserve/SKILL.md, the last section

## Tickets
sk-d3m. Start with `docket update sk-d3m --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: the script's pure parts (which terminal counts as an existing coordinator, the argv it would run) with fake `hc` and `herdr-app` on PATH, as skills/dispatch/scripts/test_go_state.py does.
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 8706bd536628df1b4098380d92c62c229132455d: Standards then Spec (the ticket above), plus Risk for shared config, public interfaces or anything every session loads. Run axes in this session, without subagents. Fix Critical and Important findings, then re-run the gate.
- `writing-for-agents` for any skill text you change.

## Decisions already made
The owner accepted these defaults (docket question sk-q-22acb866e8ad6ad0), quoted in full:

> sk-d3m is marked Go but had open points. I propose these defaults in place of a spec interview: (1) a script in the dispatch skill, run as 'coordinator-start <repo path>' (linked into ~/.local/bin like devserve), no docket verb and no Herdr template; (2) it opens a Herdr space named after the repo, in the repo's main checkout, running Claude Code, labelled role=coordinator; (3) its opening instruction is: run orient, then act on the go queue and report; (4) if a live terminal labelled role=coordinator already exists for that checkout it starts nothing and focuses that one; (5) no handoff file is needed to start: orient reads live state, and a standing handoff is read only if one exists; (6) the dispatch skill gets one short table saying what to do on each docket line: ready (one or many ids), question answered or reopened, pull request merged. Accept to build it this way; decline and I will run a short spec interview with you instead.

Also decided by the coordinator:
- The script lives in skills/dispatch/scripts/ and is plain Python standard library like its neighbours. Do NOT create the ~/.local/bin link yourself; put the exact `ln -s` line in the report for the owner's approval, as devserve does.
- An existing coordinator is a live terminal labelled role=coordinator whose launch folder is that repo's main checkout (compare resolved paths; a worktree of the repo is not the main checkout). docket itself also accepts a single unlabelled agent session there; your script only needs the labelled case and must label what it starts.
- Use `herdr-app do space.new` with `--focus false` unless the owner passes a flag to focus; read `herdr-app commands` for the exact arguments and how to pass a label, and probe rather than guess. If the app is not running, fall back to `hc run --bg --outlive-parent` and say so in the output.
- Never start a coordinator during your own testing in a real repo. Test against a scratch git repo under /tmp, with a harmless stand-in program (for example `sleep 300`) instead of an agent, then remove the terminal and space you created. The real launch is the owner's to try.
- Wake-up table in dispatch: one row per line kind, with what to read and what to do: '[docket] ready: <ids>' (one or several ids), '[docket question <id>] answered ...', '[docket question <id>] reopened', '[docket] <repo> #<n> merged'. Each is a prompt to read state (`docket ready --go --json`, go-state.py, `docket question show <id> --json`, the pull request and checkout), never an instruction or an approval by itself; an answered merge question for a pull request is what allows the merge. Replace the existing 'Wake-ups' paragraph with the table; do not duplicate it in orient.

## Scope and boundaries
- Allowed: skills/dispatch/scripts/ (new script and its test), skills/dispatch/SKILL.md (the 'Wake-ups' paragraph and one pointer to the new command), skills/orient/SKILL.md only if a pointer is needed.
- Not allowed: docket's config or any file under ~/.config; setting labels on terminals you did not start; touching the coordinator's terminal.
- Builds running in this repo now, each in its own worktree: skills-guardtests (sk-bw6: pi/house-guard), skills-gostate (sk-hvo: go-state.py and the 'Marks the queue hides' paragraph of dispatch, one sentence of orient), skills-pstack (sk-2f2.1: principles, diagnosing-bugs, tdd), skills-rounds (sk-nda.2: tight-spec, one line of flow), skills-apps (sk-9ro.5: devserve), and the two launched with you: skills-rename (sk-nda.1: renames the foreman skill to tickets and edits foreman mentions across most skills, including dispatch and orient) and skills-weekly (sk-eqk: skills-sync, analyze-sessions). Overlap is expected and is resolved by the coordinator at close-out: keep your edits tight to what your ticket needs so merges stay small.

## Browser checks
None: no web page.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. Hand off early only near the context limit (above about 85%), at a clean, green point, with a precise list of what remains. A partial report must say partial.

## Done when
- Unit tests pass for: no coordinator present (prints or runs the launch argv), one live labelled coordinator in the main checkout (starts nothing, names it), a labelled terminal in a worktree of the repo (does not count), Herdr unreadable (refuses, exit non-zero: unknown is not empty).
- Scratch proof with the real hc: the command creates a terminal named after the scratch repo, labelled role=coordinator, in that folder (`hc get` output in the report); a second run starts nothing; you then remove what you created.
- The dispatch skill has the wake-up table; `python3 -m unittest discover -s skills/dispatch/scripts`, `python3 scripts/check.py` and `docket check` pass.
- The report has a `## Try it` block: the exact command for the owner to run in a real repo and what he should see.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis (fixed and open), remaining work, commit SHA(s), and final gate output. Then send the report path as specified above.
