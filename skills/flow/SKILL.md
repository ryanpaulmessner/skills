---
name: flow
description: Use at the start of nontrivial work or to choose the next house skill.
---

<!-- house: own; router replacing mattpocock:skills/engineering/ask-matt@49dd158, superpowers:skills/using-superpowers@bb92a77, pstack:pstack/skills/poteto-mode@850d7f2 -->

# Flow

Match the work to a line below, then read that skill's SKILL.md before acting on it or describing it to the user: these lines orient, the skill decides. If a line plausibly applies, open the skill. Process skills (spec, debug) run before implementation skills.

Skills marked * are user-invoked. When one is due and the user has not started it, tell the user in chat which command to type (`/<skill> <args>`) and wait. Once they have started that step, read `../<name>/SKILL.md` and follow it. Exception: for `to-tickets`, ask its **Break into tickets** question in chat (start gate in `../to-tickets/SKILL.md`); on a yes, read the file and follow it.

## New nontrivial work

1. `tight-spec`*: goal, non-goals, acceptance checks, then a `design-pack` for a project: data, state and flow diagrams from the code, proposed state machines and stateful app flows checked with `statechart`*, mockups critiqued with `ux-critique`. Stop for user approval.
2. `to-tickets`*: approved spec → tracker epic and vertical-slice tickets with blocking edges. Runs after the user says yes to its **Break into tickets** question.
   If work changes what a user sees, follow `to-tickets`: label each affected ticket `design` and require the owner’s pick of a pictured option before building.
3. Rundown: your understanding in a few lines. Stop for user pushback.
4. `implement`*: work the repo's ticket frontier ticket by ticket. `tdd` at seams, `verify-before-claiming` before any done-claim, `code-review` per ticket.

Too big or too foggy for one session: `wayfinder`* first; when its map clears, enter at step 1.

## By situation

- Broken, failing, flaky, slow, or behaving wrong → `diagnosing-bugs`.
- Module or interface shape, where a seam goes → `codebase-design`. Survey for deepening opportunities → `improve-codebase-architecture`*.
- Domain terms, glossary, ADRs → `domain-modeling`.
- A design or implementation decision → `principles`.
- Stress-test a plan or idea → `grilling`.
- A question only running code can settle (state model, UI) → `prototype`. Whether a state machine or multi-step flow keeps its rules → `statechart`*. Keep a costly promise (race, retry, state machine, invariant) checked against the code with a repo-local verify skill → `create-formal-verification-skill`*; bring it back in line after unchecked changes → `maintain-formal-verification-skill`*.
- Facts from docs, APIs, primary sources → `research`.
- Raw incoming requests in tickets → `triage`*.
- Reporting a perf number → `benchmark-checklist`*.
- No scripted way to drive the app → `create-verification-skill`*; audit it later → `maintain-verification-skill`*.
- User corrected you → `lessons`. Periodic repo-wide sweep → `correct`*. Retrospective on a session's environment → `retro`*.
- Prose for people (docs, PR bodies, commits) → `writing-for-people`. Docs agents read (skills, AGENTS.md) → `writing-for-agents`. An article from scratch: `writing-fragments`* (explore), then `writing-shape`* or `writing-beats`* (exploit).
- Isolated branch → `using-git-worktrees`. Integrating finished work → `finishing-a-development-branch`. PR body → `pr`.
- Comment cleanup before review → `no-comments`*.
- Context hand-off to a new session, harness, or person → `handoff`*.
- Learning a concept over several sessions → `teach`*.
- A rendered screen to critique, or a heuristic evaluation → `ux-critique` (cite laws from `ux-laws`). Interface copy and empty, loading, error or feedback states → `ui-patterns`. Standalone sitemap, navigation, or labels → `information-architecture`*. Craft and polish while building UI → `emil-design-eng`. Worst-case data in a screen → `break-ui`. Build motion → `animate`; where motion is missing → `find-animation-opportunities`; dropped frames → `animation-performance`; audit or review existing motion → `improve-animations`, `review-animations`*. Name an effect → `animation-vocabulary`. Gesture and spring UI → `apple-design`. Choosing a frontend library → `pick-ui-library`*. Sonner toasts → `ask-sonner`.
- Patterns in past agent sessions, repeated corrections → `analyze-sessions`.

The one-off skill `wizard` fires on its own description. `wait-what`* is the user's re-pitch request. Upstream back-import for this skill set → `skills-sync`*.

## Operating model

- Coordinator starting or resuming a session → `orient`: fresh, read-only assessment before choosing work.
- A coordinator Claude Code session plans and dispatches build sessions as pi agents in Herdr terminals → `dispatch` (coordinator only). Each build session reports where its brief says.
- Use the `tickets` skill’s Ticket tool rule for offline tickets, document paths and untracked repos.
- Build-time questions go through the coordinator to the user in chat or docket's Questions screen (`dispatch`). Live spec interviews and grilling stay conversational. Outside chat, send each round as one docket question (see [tight-spec §3, Docket rounds](../tight-spec/SKILL.md#3-interview)).
- At coordinator close-out, a slice that changes what users see is looked at rendered and run through `ux-critique` before commit, and a diff that touches formally verified code runs that repo's verify skill (`dispatch`, [Close out](../dispatch/closeout.md)).
- At coordinator close-out, follow `dispatch`: review, return findings, commit when authorized. Then push the feature branch, open a PR, send Ryan the link and wait for approval on docket’s Pull requests screen. Never file a merge question. Follow `dispatch` [Close out](../dispatch/closeout.md) step 6 before merging. Build sessions never push.
- A repo or workspace skill that runs its own build loop wins over `dispatch` there.
- Claude subagents (Agent tool; pi `subagent`) only when the user asks for them. This overrides any skill that says to dispatch or fan out subagents: run that work sequentially in context instead, or ask first.
