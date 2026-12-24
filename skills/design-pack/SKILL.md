---
name: design-pack
description: Use before spec approval to draw data, state, flow and UI views.
---

<!-- house: own -->

# Design pack

A design pack lets the user see a feature before approving the spec: which tables change, which state
machines change, and how the main flows move through them. Save its Markdown file and mockups using
the `tickets` skill's Documents section, with the spec's slug; for a labelled ticket’s mockup round save the pack at `builds/<ticket>/evidence/design-pack.md` (and any extra views under `builds/<ticket>/evidence/`) per `dispatch` before the pictured question, owner pick and real build.

Every project-size spec needs a pack before approval. A part is skipped only when its test below holds;
write the test under its heading ("Skipped: the spec changes no table or column"). A pack with every
part skipped still exists, so the user sees that the question was asked.
- Data: the spec changes no table or column.
- State: the spec has no state table and names no state event.
- Flows: Data and State are both skipped.
- UI: the spec changes no page.

If a part does not pass its test but you cannot draw it, ask the user in chat.
Do not skip it.

## Rules

- **Draw the current state from the code, never from memory or the spec.** Read the real schema (migrations,
  schema modules, or a read-only query of a local or staging database) and the real state machine
  definitions. When the repo declares machines as data, generate from that data: for example a module
  with `states/0`, `transitions/0`, `actions/0`, or a `to_mermaid/0` function. Name the source under
  each diagram ("from: `transitions/0` of <module>, at <short sha>").
- **Mark every change.** Proposed diagrams show what is new, changed or removed, with a legend. Use
  Mermaid `classDef` styles (`added`, `changed`, `removed`) on nodes and labels like `+ column`,
  `changed column`, `- column` in ER entities (never `~`: see the Mermaid rule below).
  A reader must see the delta without comparing two pictures.
- **Only what the feature touches**, plus one hop of context (a table it joins, a machine whose event it
  fires). A pack is not a schema dump.
- **Facts only.** A table, column, state or event that does not exist yet is marked as proposed. If you
  could not read something, say so in the pack; do not draw a guess.
- **Every Mermaid block must draw in the reader's Mermaid, and you must prove it before the pack is
  saved, linked or put on a card.** Run `node <skill dir>/scripts/check-mermaid.cjs <pack.md> --mermaid <file>`.
  Use the reader’s own Mermaid bundle. Set `MERMAID_JS` to its path to omit the flag.
  Each block draws headlessly with a time limit. Exit 0 is the only pass. A block that does not parse shows
  as text on the board; a block that hangs freezes the reader's browser tab (2026-12-10). The Mermaid
  CLI is not a substitute: it has a newer Mermaid and passed two blocks that the board could not draw.
  If the script cannot run, post a `chore` card for the missing tool and wait. Never fall back to
  reading the block.
- Known faults in the board's Mermaid 11.4.1: a `~` anywhere in an `erDiagram` attribute comment hangs
  it; a second `:` in a `stateDiagram-v2` transition label is a parse error. Put labels with
  punctuation in double quotes, and keep `;` and `{}` out of labels.

## The file

```markdown
# Design pack: <feature>

Spec: <spec path> · Drawn at: <repo> <short sha> · Legend: green = added, amber = changed, red = removed

## Data
<erDiagram of the touched tables, current columns that matter plus marked changes>
<a short table: migration, what it does, reversible? backfill? rows affected (from a count if you can run one)>

## State
<per touched machine, and per app flow with rules that a user moves through over several steps:
 "Now" stateDiagram-v2 from code; "Proposed" checked directly by running `../statechart/scripts/statechart`
 against the spec's rules (no owner `/statechart` step), changes marked. Under each: events added/changed,
 guards, which code or user action fires each new event, the rules checked (or each rule that breaks, with
 its path), and the scratch path and rerun command.
 If the machine guards something costly (money, metric numbers, permissions, data two jobs write),
 add "Formal check: recommended" and the property in one sentence; to-tickets turns it into a ticket.>

## Flows
<per main user flow: sequenceDiagram user → UI → context/service → DB/jobs.
 Annotate each step that fires a state event with the machine and event ("Ticket: start_work").
 Include the failure path that matters most (refused transition, job retry).>

## UI
<links to mockup artifacts built from the app's real CSS and markup, one line each on what it shows;
 per changed screen, its states (empty, loading, partial, error, success) and their copy;
 the ux-critique findings fixed or left open; or "Skipped: the spec changes no page">
```

## Steps

1. Read the spec's Decisions (and its state table, if any). List the tables, machines and flows it
   touches. If a part passes its skip test (above), write that test under its heading now.
2. Read the current schema and machines from the code; draw "Now". Then draw "Proposed" with the marks.
   For each new or changed machine, and each stateful app flow, run `../statechart/scripts/statechart`
   directly yourself using `../statechart/SKILL.md` for how to write the `.tla`, `.cfg`, and view and
   read the report. Do not ask the owner to run `/statechart` or file an owner step for the model check:
   `/statechart` is user-invoked only for standalone use, while `design-pack` runs the script directly
   and puts its `chart.mmd`, rules checked, and any broken-rule paths in the pack for the owner to
   review. A rule that breaks is a spec gap: fix the spec, or ask the user, before approval. If the
   toolchain is missing (neither `mise` nor `JAVA` + `TLA2TOOLS` works), ask the user to install it
   (see `../statechart/SKILL.md`) and wait rather than drawing by hand.
3. Draw the flows. Every state event named in the spec appears in at least one flow; every new table
   is written or read in at least one flow. A gap here is usually a gap in the spec: fix the spec too.
4. UI part: if the spec changes a page, build or link mockups (repo rules on mockups apply).
   - For new pages, new navigation sections, or renamed areas, map the affected hierarchy and labels
     yourself before drawing. Build a separate rough mockup for every structure or navigation option
     the owner needs to choose between. Show the structural difference in each mockup.
   - List each changed screen's states and their copy, using the `ui-patterns` skill.
   - Run the `ux-critique` skill on the rendered mockups (all its visual lenses; `heuristic-evaluation`
     for a multi-step flow). Fix what the mockup can fix; list the rest in the pack.
   - When presenting the pack, put each option's mockup alongside its label in the owner's choice.
     Ask for the pick only once every option is pictured.
5. Save the file at the resolved pack path and give the user that path.
6. Present it with the spec: one line per part on what changes, and any spec fix the pack forced.

Done when every part has diagrams or a passed skip test, `check-mermaid` exits 0 on the pack, each "Now" diagram names its source, and the
user has the pack in front of them before approving the spec.
