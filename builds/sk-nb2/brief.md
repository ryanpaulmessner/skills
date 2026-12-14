# Brief: sk-nb2 — README for the skills repo, and the README rule

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t1. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-readme on docs/sk-nb2-readme (base 051c0dcf1c5ed84e2359d8b9238bdc5bc649efcb). One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Granular commits on this branch are authorized; hooks must pass, never --no-verify.
- This repo uses docket for ticket and document commands. Do not create, edit or close tickets. Never run foreman service verbs or start its units, never bd.
- Never stop or restart herdr-core or quit Herdr. Never run hc with XDG_RUNTIME_DIR changed. Use /usr/bin/rm. If a safety hook refuses a command, report it; do not work around it.
- A question for Ryan goes to the coordinator: `hc send t1 "[sk-nb2 question] <question, options and recommendation>"`, then wait.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-nb2/report.md, then `hc send t1 "[sk-nb2 report] /home/rpmessner/dev/utils/skills/builds/sk-nb2/report.md"`.

## Goal
Ryan: "we should add a nice readme to skills; also we should have a rule about updating readme's, maybe not every single small ticket but toward the end of epics". Deliver both: a README.md a person arriving cold would be glad to find, and the rule placed where it will actually be applied.

## Read first
AGENTS.md (mandatory before editing here; note the always-on token budget and house markers); `docket show sk-nb2`; catalog.toml; skills/flow/SKILL.md (the map); scripts/ (link.py, check.py, sync.py and what each really does: run them with --help or dry run); skills/writing-for-people and skills/writing-for-agents (use them: the README is for people, the rule is for agents); docs/ and reports/ layout; pi/house-guard.

## Decisions already made
- README audience: Ryan in six months, and a colleague he shares the repo with. It is not agent instructions (AGENTS.md stays the agent file) and not a catalogue dump.
- Contents, in this order unless you find a better one and say why: one paragraph on what this is and where it came from (one rationalized set from several upstream sources plus house skills); a diagram or short table of the working flow from idea to merged change, naming the skill at each step; how to find a skill for a task (grouped by purpose, one line each; generated or checked against catalog.toml so it cannot rot silently: prefer a small check in scripts/check.py or a test over hand-maintenance, and say what you did); install and link on a new machine, for Claude Code and pi; adding or changing a skill and the checks to run; how upstream sync works; where tickets and build records live. Keep it scannable; no badges, no emoji, no marketing.
- Every command shown was run by you in this worktree (dry-run flags where a command would change the machine: do not relink or change ~/.claude, ~/.agents or ~/.pi). Say in the report which were run and their result.
- The rule: at epic close (the step where the coordinator closes the last child and the epic), update the repo's README for what a reader now needs to know, or record in the close reason that nothing a reader needs changed; a repo without a README gets one then. Not per ticket. Find the single right place for it in the skills (likely dispatch close-out and/or to-tickets where an epic is defined, or the foreman skill's close guidance) and add it once, tersely; do not duplicate it across skills. Stay inside the always-on budget.
- Do not edit ~/dev/AGENTS.md or the dotfiles repo: the coordinator adds the matching line there.

## Skills
writing-for-people for the README; writing-for-agents for the rule (check the wording changes behaviour); verify-before-claiming.

## Done when
README.md exists and is accurate; python scripts/check.py passes (0 errors, within budget); unit tests for dispatch and devserve scripts and pi/house-guard/test.ts pass; the rule is in exactly one place.

## Report back
What you wrote and why in that order, commands run with results, where the rule went and its exact wording, check output, commit SHAs. Then send the report path.
