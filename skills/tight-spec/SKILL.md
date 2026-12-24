---
name: tight-spec
description: "Interview the user into a bounded, measurable spec before building, then hand it to to-tickets. Use for /tight-spec, 'spec this out', vague or drifting-scope requests, cross-module changes, or refactors."
disable-model-invocation: true
---

<!-- house: merge; from: own:skills/tight-spec@pre-merge, mattpocock:skills/engineering/to-spec@49dd158, mattpocock:skills/productivity/grilling@49dd158, mattpocock:skills/engineering/grill-with-docs@49dd158, superpowers:skills/brainstorming@bb92a77, pstack:pstack/skills/sharpen@850d7f2, pstack:pstack/skills/figure-it-out@850d7f2; not taken (catalog drops): pstack interrogate, pstack how, mattpocock grill-me; house edit 2026-10-16: state table in Decisions; 2026-10-29 (sk-fip): state rules for statechart, UI states, IA prompt; 2026-12-13 (sk-nda.2): docket interview rounds; 2026-12-18 (sk-8uy): project spec ticket and docket questions -->

# Tight Spec

Use before implementing work whose scope can drift: cross-module changes, vague feature requests,
refactors, "while we are here" work. Its job is to stop over-reading scope and make completion measurable
before code starts. Output: a spec the user approves, handed to `to-tickets`.

<HARD-GATE>
Nothing gets built until the user approves the spec. Building includes product code, scaffolding,
installing dependencies, and creating build tickets (epics or implementation slices). Reading, exploring,
opening the one project spec ticket in step 2, and throwaway spikes the user agreed to are fine; keeping a
spike is a new request that comes back through this gate.
</HARD-GATE>

## 1. Ground yourself

- Read the local `AGENTS.md`/`CLAUDE.md`, plus `GLOSSARY.md` and ADRs in the area if they exist. Use the
  project's vocabulary in every question and in the spec; respect existing ADRs.
- If the request already holds everything that matters ("make the icon cornflower blue"), skip this skill:
  do it and say what you did.
- If the conversation already settled the decisions, size it (step 2), then synthesize (step 4); confirm only what is genuinely open.

## 2. Restate and size

Restate the concrete objective in one paragraph, including why the user wants it. Then size it in plain
words (the user can override):

- **Small change** — spec stays in chat; no tickets unless the user asks.
- **Project** — full spec, then `to-tickets`.
- **Several independent projects** — say so, agree an order, spec one at a time.
- **Too big for one session and the route is unclear** — stop and suggest `wayfinder` instead.

If it grows mid-interview, stop, say so, and step up a size.

For a **project** only:

1. Choose the spec path (`docs/specs/<slug>.md`) from the `tickets` skill's Documents section and keep that slug and path for the handoff.
2. In a docket repo (`docket.toml` present), open one **spec ticket** in the main checkout before starting the interview (unless one already exists for this spec):
   ```bash
   docket new "Spec: <short title>" --type decision --body "<proposal>"
   ```
   Fill all seven headings from `tickets` → Docket approval parts (`## For you`, `## Why now`, `## Touches`, `## Leaves alone`, `## How to check`, `## Risk or cost`, `## Visual change`) in order, naming the draft spec path and stating that no build tickets are filed until spec approval. This is the only ticket opened before approval; do not open an epic or build tickets yet. Small-change specs open no ticket until approval.

## 3. Interview

**Facts are your job; decisions are the user's.** Never ask the user something you can look up (code,
config, docs, tool output). Explore yourself, or dispatch a read-only subagent for wide searches; ask
the questions that don't depend on the answer while it runs.

**In chat, ask one question at a time.** Questions answered live in chat need no docket record. For `grilling`, keep its live rounds.

**Docket rounds (both skills).** For any interview question the owner may answer later away from chat, or
when the brief or owner routes questions to docket, group all independent questions ready now into one
round (one ask per record). Build sessions send the whole round to the coordinator, who files it. From the
main checkout, file the round on the spec ticket through `ask.py` (per `tickets` → Owner asks):

```bash
python3 ~/.agents/skills/dispatch/scripts/ask.py question <spec-id> --kind text --title '<subject>' --ask '<numbered questions with recommendation for each>'
```

(Use `--kind choice` with `--option`/`--recommend` or `--kind confirm` when a single question fits those
kinds.) Wait for the owner's answers before asking anything that depends on them.

Each question gets a short title, the context needed to answer it, and your recommended answer, worded
so "yes" accepts it:

```
**Q: <title>** — <question; options only if the user is stuck or the fork is real>
Recommended: <your answer, one line on why>
```

Ask in dependency order: settle the decisions others hang on first. Prefer anchored questions ("walk me
through the last time this bit you", "if it could only do one of these well, which?") over abstract
ones. A guess they can correct often beats a question.

**Hunt the scope traps.** Press on each that applies:

- adjacent features that sound related but are not required
- cleanup/refactors the objective doesn't need
- hidden dependencies on live services, user state, or environment
- narrow remediation vs. broad redesign — which did they mean?
- constraints that don't serve the goal (loosen them as readily as you add ones that do)
- a state machine or a multi-step app flow with no stated rules: ask what each state allows and
  forbids, in the user's words; those rules are what `statechart` checks in the design pack
- a UI change with unnamed states: what the screen shows while empty, loading, partly loaded, on error
  and on success, and the words it uses (the `ui-patterns` skill's list); a new page or a new place in
  the navigation: name `information-architecture`* to the user

**Design alternatives.** Where the approach has a real fork, think of several options privately, drop the
weak ones (including any that fight the stated why), and present 2–3 with tradeoffs and your pick. Don't
manufacture forks where the path is obvious.

**Play back as you go.** When one part is clear, describe it back in a few lines, marking your guesses and
defaults as yours — a default the user never heard is one they couldn't reject. Ask what's wrong or
missing.

When a term gets sharpened or a hard-to-reverse decision is made, offer to record it with the
`domain-modeling` skill (glossary/ADR) if the repo keeps them.

Stop interviewing once the next implementation step is clear and bounded. Better, not bigger.

## 4. Write the spec

```markdown
## Goal
<one sentence: the behavior or artifact that changes>

## Why
<the user's motivation, in their terms; what success looks like to them>

## Non-goals
<explicit boundaries, incl. anti-goals: what would make this a failure even if it technically works>

## Decisions
<numbered; each marked (user) or (agent call). Modules and interfaces touched, contracts, schema.
Nontrivial state mechanics, and each app flow a user moves through over several steps: include the
state table (states, events, transitions) per the principles skill's `state-machine-skeleton`, plus its
rules: one line per thing a state allows or forbids, in the user's words.
UI changes: each changed screen's states and their copy.
No file paths or code — they go stale. Exception: a prototype snippet that pins a decision better than
prose (state machine, schema, type shape), trimmed and labeled as from a prototype.>

## Acceptance checks
<observable, falsifiable evidence the work is done. Name the baseline to compare against where one
exists ("old value vs new value"). At least one check from outside the code under change.>

## Verification plan
<tests, commands, screenshots, probes, traces. Name the test seams: prefer existing seams, then the
highest one possible; fewest seams wins. Confirm the seams with the user.>

## Ask-first boundaries
<actions that exceed the spec and require another checkpoint>

## Left to the builder
<choices deliberately not decided here>
```

For a project-size spec, save the spec at the draft's spec path and run the builder check in `references/builder-check.md` before handing it over.
Then run the `design-pack` skill: data, state, flow and UI views beside the spec, "Now" drawn from the code,
proposed machines checked with `statechart`, mockups critiqued with `ux-critique`. It
is required for a project spec; a part is skipped only by the skip tests in `design-pack`. Fold any gap the pack
exposes back into the spec.

For any visible change, even outside a project spec, prepare named options with `design-pack` images for every change. Spec approval is not design approval. Follow `to-tickets`: label each affected ticket `design`, ask on that ticket with `--kind design`, named options, `--design-options` JSON (option → change → optional shared `before` and required `after`) and one `--evidence` per distinct image URL in order. Use same-repo `pr-assets`: `https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true`. Where pictures stay local (`pr` → Evidence), use `builds/<ticket>/evidence/NAME/FILE.png` paths. Only the owner picking a pictured option approves it. No separate Accept.

## 5. Gate and hand off

Before asking for approval, you must be able to answer:

- What exact behavior or artifact will change?
- What is intentionally not changing?
- What evidence will prove the change worked?
- What action would exceed the spec and require asking first?

Present the spec with a short list of the calls you made, and for a project the design pack (one line per
part on what changes). "Sounds good" to an idea is not approval of a
spec you haven't shown. Once approved: for a project, ask the **Break into tickets** question from the
`to-tickets` skill's start gate (read `../to-tickets/SKILL.md`) in chat; on a yes, follow
that file. For a small change, proceed through the normal workflow.

On project-spec approval, pass the slug, spec path, pack path, and spec ticket ID (if opened) to `to-tickets`. In a docket repo, if the spec or handoff waits on an action only the owner can do (for example, running `/tight-spec` on another spec ticket), file a step on that ticket from the main checkout with `python3 ~/.agents/skills/dispatch/scripts/ask.py step <id> '<instruction>' --then '<next action>'` (per `tickets` → Owner asks) so it appears in docket's Your steps — never leave an owner-only action as chat text only.
