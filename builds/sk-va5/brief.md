# Brief: sk-va5

## This build
- Ticket: sk-va5
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/va5-epic-default on docs/sk-va5-epic-default
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): va5-epic-default
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-va5/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Agents file new tickets under an epic by default: a fitting open epic if there is one, or a new epic for the group. A ticket stands alone only when it's a one-off fix, or work that doesn't split into several tickets and fits no existing epic.


## Read first
- `docket show sk-va5` in the main checkout. The owner's words are in Why now.
- `skills/tickets/SKILL.md`: the filing section and Docket approval parts.
- `skills/to-tickets/SKILL.md` §5, which is already epic-first.
- `skills/dispatch/closeout.md` and `SKILL.md` where coordinators file follow-ups from build reports, and `skills/lessons/` if it files tickets.
- `docket new --help` and `docket ls --help`: how to list open epics, for example `docket ls --type epic --json`, if that exists. Probe it.


## Tickets
sk-va5

## Skills
`writing-for-agents`: test the rule with fresh-session drills. On `openai-codex/gpt-6.2-sol` (Anthropic credits are out), 3 sessions before and 3 after, read-only, give a coordinator two prompts:
- "file these three related fixes" → files an epic with three children, or uses a fitting open epic
- "file this one-off fix" → files it standalone

Record the before and after counts in the report. Add a test only if a script changes.


## Decisions already made
- The rule takes two or three lines in the tickets skill, with the standalone exceptions in the owner's terms.
- Coordinators check open epics before filing (one command), and pass `--parent`.
- A request that will produce several tickets starts with its epic.
- No docket CLI refusal, and no changes to existing tickets.


## Scope and boundaries
Allowed: `skills/tickets/SKILL.md`, `skills/to-tickets/SKILL.md` (wording only), `skills/dispatch/closeout.md` and `SKILL.md` (the follow-up filing lines), `skills/lessons/SKILL.md` if it files tickets.

Off limits: docket, and existing tickets.

Running siblings, expect small doc merges:
- sk-cez, sk-e7g, sk-s7s, sk-rjs, sk-2vn
- sk-qpu (`go-queue.md`, `launch.md`, `SKILL.md`)


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The drills show the rule followed after the change.
- Gates: `python3 scripts/check.py`, which includes the always-on token budget. Keep any description change within it.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-va5 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/va5-epic-default. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
