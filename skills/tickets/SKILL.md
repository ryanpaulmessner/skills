---
name: tickets
description: Use for tickets, doc paths, docket questions, steps, go marks, capacity or stages.
---

<!-- house: own -->

# Tickets

## Ticket tool

Choose in the repo that owns the tickets or documents, not necessarily the code repo.

- **`docket.toml` present:** set `TICKETS=docket`. Read `docket --skill` for ready work, owner questions (`docket question new` and `wait`), go marks and capacity before dispatch. For stages, see `docket stage --help`.
- **Only `tickets/`:** use the fallback below until approved docket adoption.
- **Neither:** untracked. Stop unless the owner approves onboarding.

Across skills, `$TICKETS ready` lists unblocked work, not approval. Inspect warnings and run `$TICKETS check` after edits. The coordinator creates tickets in the main checkout and closes them after verification and any authorized commit. Builders report new work and send questions to the coordinator (`dispatch`), who raises them with the owner and waits for an answer.

### Onboard a repo to docket

Never migrate as part of another task. Get Ryan’s approval first, by docket question in a configured repo or in chat. Then, in the target repo’s **main checkout**:

1. Run `docket init` for a new repo, or `docket init --adopt` for `tickets/` without `docket.toml`. Skip this step if `docket.toml` exists.
2. Run `docket check`. Stop if it fails.
3. Run `docket repo request`. Only Ryan adds the repo from the docket window. Never edit his config.

See `docket --skill` → Onboard a repo.

### Owner asks (docket coordinators)

If `docket question new`, `docket step create` or `docket hold` warns on stderr that the repo isn’t in Ryan’s config, the record won’t reach him. Request the repo as above or ask in chat.

- Decision: `docket question new` with a recommendation and, for a choice, options.
- Action only Ryan can take: from the asking Herdr terminal run `docket step create 'Run <command> and report <expected result>' --ticket <id> --copy '<command>' --then 'Resume <id>: <next action>'`. Use one line per field. Omit `--copy` if there's no command or path to copy.
- PR approval: use the Pull requests screen (see Boundaries). If the repo isn’t listed, name the PR to Ryan in chat or request the repo. Never file a merge question; docket refuses it.

On `[docket step <id>] done` or `cannot do`, read `docket step show <id> --json`. If done, independently check the result where possible before resuming the ticket in `then`. If the check fails, stop. For `cannot_do`, read `reason` and replan.

Use `docket hold <id> --reason '<fact needed>'` for approved work waiting on a fact. Add `--waits-on <ticket-id>` for a ticket dependency. A hold ends on release, a linked owner step’s outcome or settled closure, not merely a queue refresh.

### Fallback: `tickets/` without `docket.toml`

Set `TICKETS=foreman`. Use only offline ticket and document verbs (`foreman ready`, `show`, `ls`, `tree`, `new`, `update`, `note`, `dep`, `close`, `reopen`, `check`, `doc path`). Never run foreman service verbs or start its units. Ask the owner in chat.

For legacy repos, check `~/.config/foreman/foreman.toml` or `foreman.local.toml` for merge policy. Generated machine docs live in `docs/machines/<name>.md`. `foreman adopt` is only for explicitly approved, one-way beads conversion in the main checkout, not docket onboarding.

## Documents

Use the Ticket tool rule above. Get document paths from `$TICKETS doc path`; do not invent a location. The layout is:

| Path | Holds |
| --- | --- |
| `docs/*.md` | Long-lived repo documents |
| `docs/specs/<slug>.md`, `<slug>.design.md`, `<slug>/` | Project spec, design pack, mockups and audits |
| `docs/adr/NNNN-<slug>.md` | Architecture decisions |
| `builds/<ticket-id>/` | Working documents for a ticket (use the epic id for epic-wide work) |
| `notes/<YYYY-MM-DD>-<kind>-<slug>.md` | Documents not about one ticket |
| `handoffs/<coordinator>.md` | A coordinator's standing handoff |

Slugs are lowercase kebab-case, at most 40 characters. Note kinds: `research`, `diagnostic`,
`audit`, `update`, `message`, `check`, `decision`, `retro`.

Fixed names inside a ticket's build directory:

| Name | Holds |
| --- | --- |
| `brief.md`, `brief-r2.md` … | Builder prompts, including fix rounds |
| `message-r<N>.md` | Follow-up to a running builder (starts at 1) |
| `report.md`, `report-r2.md` … | Builder reports |
| `review.md`, `review-r2.md` … | Reviews |
| `loop.md` | Loop state |
| `pr.md` | PR body |
| `plan.md` | Build plan |
| `evidence/` | Screenshots, verify runs and logs; any names inside |

`$TICKETS doc path <kind> <ticket-id>` prints an absolute path in the **main checkout of the
repo holding the ticket**, never the builder's worktree or code repo. Supported ticket kinds are
`brief`, `message`, `report`, `review`, `loop`, `pr`, `plan`, `evidence`; `--next` selects the next
free round. Brief/report/review round 1 has no suffix; later rounds use `-r<N>`. Resolve the
brief and report with `--next`, check their rounds agree, and give the builder the explicit absolute
report path in the `dispatch` brief. Write to the supplied path, even from another checkout.

For an unticketed note, run `$TICKETS doc path note <kind> <slug>` in the intended repo. The CLI
prints today's path. It does not allocate specs, design packs, ADRs or standing handoffs: use the
table for those, keeping the draft's spec slug and the coordinator's identity. Create needed parent
directories before writing. On a CLI error, read the diagnostic rather than inventing a path.

Text documents are committed by the coordinator with ticket commits. Evidence stays in the main
checkout and is git-ignored (`builds/*/evidence/`). Throwaway scripts and logs belong in the agent's
scratchpad or `/private/tmp`, not this document layout.

On commit, `$TICKETS check` refuses newly added `.md` and `.html` documents outside the layout.
`README.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md` anywhere and the repo's `[docs] allow` globs
are exempt. Existing files in `[docs] legacy` folders may be edited, not newly added. Errors name
the file and the `$TICKETS doc path` command for its replacement.

## Boundaries

- A coordinator may push a named feature branch (`git push -u origin <branch>:<branch>`, destination spelled out; create branches with `--no-track`) and open a PR; main and master are never pushed. Send Ryan the PR link and wait. Approve on docket’s Pull requests screen records Ryan’s answer. Verify it for this PR before merging (`dispatch`, [Close out](../dispatch/closeout.md) step 6); chat approval of this PR counts only with the merge-approval rule off. Build sessions never push.
