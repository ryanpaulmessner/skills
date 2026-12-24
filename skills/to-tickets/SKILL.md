---
name: to-tickets
description: "Break an approved spec, plan, or conversation into tracer-bullet tickets with blocking edges and acceptance criteria, published under an epic in the repo's tracker. Use for /to-tickets or after tight-spec approval."
disable-model-invocation: true
---

<!-- house: adapt; from: mattpocock:skills/engineering/to-tickets@49dd158, superpowers:skills/writing-plans@bb92a77, pstack:pstack/skills/figure-it-out@850d7f2 -->

# To Tickets

Break a spec, plan, or conversation into **tickets**: tracer-bullet vertical slices, each declaring the
tickets that **block** it, published to the repo's tracker. Then give a short rundown and stop for pushback.
This skill plans; it never starts implementing.

## 0. Start gate

Even a small change to layout, colour or interface copy needs **ticket-level design approval**. When publishing the tickets:

1. Label each affected build ticket `design` in the main checkout. Preserve other labels. An epic label or answer does not count. On Go with mockups missing, launch a **design round** on that ticket (`dispatch` → `launch.md`, `## Design` line `Design round: mockups only`). Never drop the label or write None. The coordinator publishes only the images (or keeps them local) and retires the round per `closeout.md`.
2. Confirm all docket readers support named sides and the repo has a single GitHub origin (not needed for local pictures). File `docket question new --ticket ID --kind design` with `--title`, `--ask` naming every change and one `--option` per choice. Label mockups as mockups.
   - `--design-options '{"Blue":{"badge":{"before":"OLD","after":"BLUE"}},"Red":{"badge":{"after":"RED"}},"Neither":{}}'`: give each change its shared `before` once, on the first option showing it. Omit `before` throughout for a new screen. Give each pictured change its own `after` in each option. Keep fixture, state, width and capture path identical on both sides.
   - Replace placeholders with `design-pack` images from that origin’s `pr-assets`: `https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true` (40 lowercase hex digits; see `pr`). Where pictures stay local (`pr` → Evidence), use `builds/<ticket>/evidence/NAME/FILE.png` instead of URLs. Limit the question to 16 pictures. Pass one `--evidence` per distinct URL or path in option and change order, Before then After (here: OLD, BLUE, RED).
   - Answered questions using URL lists still publish. Never mix lists and named sides in one question.
3. Wait for the owner to **pick a pictured option**. No separate Accept. Require `design_approved: true` from `docket question show QUESTION --json` before launching the real build in a fresh worktree. Go and merge approval are separate.

Uncovered visible change? Stop. The coordinator marks the ticket and asks again. To revise, withdraw the current proposal first if unanswered, then pass `--supersedes QUESTION` on the new one. Neither builders nor coordinators may change labels to bypass review.

Run this skill only when one of these is true:

- The user typed `/to-tickets` in this session.
- The user said yes in chat to **Break into tickets** for this spec. The
  Skill tool cannot start this skill, so read this file (`to-tickets/SKILL.md` in the skills directory)
  and follow it.

Otherwise, with an approved spec in hand, ask in chat "Break <spec name> into tickets?" and wait. Do
not start on your own judgement.

If `tight-spec` opened a `Spec:` decision ticket for this project, keep its ID as the epic: on approval, convert it with `$TICKETS update <spec-id> --type epic` (adding `--title "<epic title>"` to drop the `Spec:` prefix if the epic title differs) and file every build ticket as its child (`--parent <spec-id>`). Do not close the spec ticket at approval or create a separate epic.

## 1. Gather context

Select `$TICKETS` per the `tickets` skill. Without `tickets/`, stop and ask about onboarding in the main checkout. Never initialize or migrate a repo as part of publishing.

Work from the conversation. If the user passes a reference (a ticket id, a spec path), read its full
body, Notes and children with `$TICKETS show <id> --json` and `$TICKETS tree <id> --json`.

For a project spec, read its design pack at the path defined in the `tickets` skill's Documents section. If it is missing, stop and
run the `design-pack` skill, then show the pack to the user before drafting tickets: the user approves
a spec with its pack, never without. A pack part may say "Skipped" only with one of the skip tests in
`design-pack`; any other skip goes back to the user in chat.

## 2. Explore the codebase

If you haven't already, explore enough to know the current state. Use the project's glossary vocabulary
in titles and descriptions, and respect ADRs in the area. Look for prefactoring that makes the work
easier: "make the change easy, then make the easy change."

## 3. Draft vertical slices

<vertical-slice-rules>

- Each slice cuts a narrow but COMPLETE path through every layer (schema, API, UI, tests): vertical, NOT
  a horizontal slice of one layer.
- A completed slice is demoable or verifiable on its own.
- Each slice fits in a single fresh context window.
- A ticket is the smallest unit that carries its own test cycle and is worth a reviewer's gate. Fold
  setup, config, scaffolding, and docs into the ticket whose deliverable needs them; split only where a
  reviewer could reject one ticket while approving its neighbor.
- Prefactoring goes first. Among independent slices, put the riskiest unknown first.

</vertical-slice-rules>

Give each ticket its **blocking edges**: the tickets that must complete before it can start. Only real
gates — a ticket with no blockers can start immediately, and parallel work stays parallel.

When one ticket hands a named contract to another (a function, message, schema, event), note it under
**Interfaces** in both: what it produces, what it consumes. Names and shapes, not file paths.

**Wide refactors are the exception.** One mechanical change whose blast radius fans across the codebase
(rename a column, retype a shared symbol) can't land green as a vertical slice. Sequence it
expand–contract: expand (add the new form beside the old) → migrate call sites in batches sized by blast
radius, each blocked by the expand → contract (delete the old form), blocked by every batch. If batches
can't stay green alone, they share an integration branch and all block a final integrate-and-verify
ticket; green is promised only there.

**Self-check before showing the user:**

- **Coverage** — every spec acceptance check and decision maps to a ticket. Add tickets for gaps.
- **Failure modes** — inputs or conditions the spec implies but no ticket exercises get an acceptance
  criterion on the ticket that owns that code.
- **States** — each UI ticket's acceptance names every state its screen can enter (empty, loading,
  partial, error, success) with its copy, per the `ui-patterns` skill; each ticket that adds or changes
  a state machine names the rules it must keep, from the spec's state table. A ticket that adds a
  feature with states (a status, a mode, a flow with steps) names its machine also when the spec has
  no state table: the house rule in the principles skill's `state-machine-skeleton` is binding. A pack line "Formal check:
  recommended" becomes its own ticket, blocked by the build ticket: run `create-formal-verification-skill`*
  on the built code for that property (the user starts it; it leaves a repo-local verify skill).
- **No empty lines** — "handle edge cases", "add validation", "TBD" decide nothing. Replace or delete.
- **Proportion** — tickets carry decisions, not transcripts of the code.

## 4. Rundown and pushback

Present the breakdown as a numbered list. For each ticket:

- **Title** — short, descriptive
- **Blocked by** — which tickets (if any)
- **What it delivers** — the end-to-end behavior it makes work

Ask:

- Does the granularity feel right (too coarse / too fine)?
- Is each blocking edge a genuine gate?
- Should any tickets merge or split?

Iterate until the user approves in chat ("publish"). Do not publish before approval.

## 5. Publish

Publish from the main checkout in dependency order (blockers first), so each blocker names a real id.
Build sessions hand ticket proposals to the coordinator rather than allocating ids in worktrees.

On docket, follow `tickets` → Epic-first filing and Docket approval parts. In the `references/files.md` commands pass the full proposal to `--body`, with the spec or child content below under `## Details`, not the raw spec or slice.
For visual bugs, follow the picture attachment rule in [`tickets` → Docket approval parts](../tickets/SKILL.md#docket-approval-parts).

- **Epic.** If the source is an existing ticket, it is the parent: don't close it or rewrite its body,
  but set its type to `epic` if it is not one already (`$TICKETS update <id> --type epic`). Otherwise
  use a fitting open epic. If none fits, create one first with the approved spec (Goal, Non-goals,
  Acceptance checks, Ask-first boundaries) so every ticket inherits it from one place.
- **Files (`tickets/`).** Follow `references/files.md`: one `$TICKETS new` per ticket with `--parent`
  and `--blocked-by`, and a body with What to build, Interfaces if any, and Acceptance checkboxes.
  Run `$TICKETS check`; verify the created ids and edges before handing the files to the coordinator
  for an authorized commit.

Avoid file paths and code snippets in tickets — they go stale. Exception: a prototype snippet that pins a
decision better than prose (state machine, schema, type shape), trimmed and labeled.
Give each ticket the slice of the design pack it builds: the ER fragment for its tables, the proposed
transitions it adds, the flow it makes work. Copy the Mermaid block (trimmed to that ticket) and link
the pack; the builder builds to that shape.

## 6. Hand back

On docket, when a published ticket's next action is something only the owner can do (for example, running `/tight-spec` on a spec ticket), file a step on that ticket from the main checkout with `python3 ~/.agents/skills/dispatch/scripts/ask.py step <id> '<instruction>' --then '<next action>'` (per `tickets` → Owner asks) so it appears in docket's Your steps — never leave it as chat text only.

If `tight-spec` opened a `Spec:` decision ticket for this project, confirm it is now the open epic (`--type epic`) with all published build tickets as its children (`--parent <spec-id>`), and leave it open — nothing is closed at approval.

Report the epic and ticket ids with titles and the frontier: files use
`$TICKETS ready --json | jq --arg epic "$EPIC" '[.[] | select(.parent == $epic)]'`;
Say what can start now and what could run in parallel.
Then stop. Implementation starts only when the user says so.
