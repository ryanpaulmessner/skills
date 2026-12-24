# Spec: merge rules follow project type

Ticket: sk-zss · Owner answers: sk-q-1c51e48d712f466e (yes to all seven)

## Goal
Each project has a type, and the type decides what a pull request needs before an agent may merge it: production keeps the owner's Approve at the current head, personal merges on a passed gate and a clean review, prototyping merges on a passed gate.

## Why
Owner, 2026-12-19: "our merge strategy should follow our different project types, from 'full production' to 'personal' to 'prototyping'", "we may have others too". One rule for every repo means approving pull requests in projects where approval protects little, and the queue of Approves slows everything. Success: the owner approves only where it matters, sees everything else as a notice after the fact, and no agent can lighten its own rules.

## Non-goals
- Changing build launching, slots, review content or the stage graph beyond skipping review for prototyping.
- work_mac projects (they stay production until the owner says otherwise there).
- Auto-merge by GitHub (`--auto`) or merging without a pull request.
- Failure: any path where an agent's edit to a repo, a ticket or a loop record changes which rule applies to it.

## Decisions
1. (user) Types are data. A type is a named merge rule; adding one is one entry, not code. Starting types: production, personal, prototyping.
2. (user) production: pull request, full gate, agent review, owner Approve on the current head in docket, merged by the coordinator pinned to that head. Today's rule, unchanged.
3. (user) personal: pull request, full gate and agent review; the coordinator merges once the gate passed and the review is clean at the current head, without Approve. The owner gets an Inbox notice with the pull request link. A pull request whose Merge Danger says one-way door needs Approve.
4. (user) prototyping: the gate is "it builds and its tests pass"; no agent review round; the coordinator merges straight away and the owner gets a notice.
5. (user) A project's type lives in the owner's docket project settings on each machine (beside the project list), never in the repo. Agents cannot write it (owner-only file, guarded like other owner records).
6. (user) Always production, whatever the type: a pull request that changes the merge guards and hooks, the factory's gates and merge rules, or the type settings. Each project's settings list its protected paths; the defaults cover `agents/claude-hooks/`, `pi/house-guard/`, `factory/` and `.factory/`.
7. (user) Starting types: production for docket, skills and dotfiles; personal for form-engine, ui-o-matic, wow-addons and we_go_next_dev; prototyping for the new foreman runner until its first release. A project with no type is production.
8. (agent call) One seam. `docket pull show` stays the only verdict every guard reads (the Claude Code merge hook today; pi's house-guard and the agy hook follow it). It gains reasons `type_personal` and `type_prototyping` beside `owner_approved` and `records_only`, with `approved: true` only when the type's conditions hold at the pinned head. The guards keep refusing anything not approved, so no guard learns about types.
9. (agent call) Where the type definitions live. The owner chose "defined once in the shared factory". The approval half of each type (needs Approve, needs clean review, needs gate) is what docket's verdict reads, so it must sit where agents can't change it: docket reads the type table from skills' `factory/factory.yaml` on skills' default branch (cached, like `records_merge` reads the default branch's `docket.toml`), and that file is a protected path (decision 6), so changing a type needs Approve. The stage half (prototyping skips review) is read by dispatch from the same entry.
10. (agent call) Evidence for "gate passed" and "review clean" is the build's loop record at the pull request's head: the stage log's `build → review` and `review → publish` moves carry the head SHA. docket reads them from the records branch's copy of the loop record (published by close-out) or the local main checkout. This is agent-attested by design: personal and prototyping trust the agents; production does not.
11. (agent call) One-way door: docket reads `**Door:** one-way` from the pull request body (the `pr` skill's Merge Danger). Present means owner Approve, whatever the type.
12. (agent call) Notices: after a typed merge, close-out writes an Inbox message per pull request ("Merged by the personal rule", link, head, Revert hint). Inbox is a reader, so this adds no decision.
13. (agent call) No window change in this spec. Showing a pull request's type and what it still lacks on the Pull requests screen is a separate design ticket (mockups first). Owner Approve keeps working on every type and always allows the merge.

### Verdict table (from the spec; implemented as a pure function)

| Type | Protected path or one-way door | Gate at head | Review clean at head | Owner Approve at head | Verdict |
| --- | --- | --- | --- | --- | --- |
| any | — | — | — | yes | owner_approved |
| production | — | — | — | no | not approved |
| any | yes | — | — | no | not approved |
| personal | no | yes | yes | no | type_personal |
| personal | no | no or yes | no | no | not approved |
| prototyping | no | yes | — | no | type_prototyping |
| prototyping | no | no | — | no | not approved |

Rules, in the owner's words: production "your Approve on the current head before any merge"; personal "merges once the gate passes and review is clean, without your Approve", "a one-way door still asks for Approve"; prototyping "it builds and its tests pass … merges straight away"; "an agent can't change its own project's type to skip Approve".

## Acceptance checks
- docket and skills (production): `docket pull show` on an unapproved open pull request still returns `approved: false`; the merge hook still refuses; baseline is today's output, byte for byte, for production projects.
- form-engine (personal): a pull request with a published loop record showing gate and review at its head returns `type_personal`; the hook allows the pinned merge; an Inbox notice appears. Push one more commit: `approved: false` until gate and review are recorded at the new head.
- A personal pull request touching `.factory/` or with "one-way" in Merge Danger returns `approved: false`.
- An agent shell cannot write the type settings (permission denied), and a pull request changing them returns `approved: false` on every type.
- From outside the code under change: the owner merges nothing by hand for a week of personal-project work, and every merge appears in the Inbox.

## Verification plan
- The verdict as a pure function with the table above as its test (one case per row plus the head-moved case), in docket-core.
- `docket pull show` CLI tests per reason, with fake loop records and pull request JSON (existing seam).
- The merge hook's existing tests plus one per new reason (dotfiles `test_merge_approval.py`); pi house-guard and agy hook tests if they read the verdict.
- One real personal-project build through to an automatic merge, and one production build that still waits for Approve.

## Ask-first boundaries
- Any change to how production verdicts are computed.
- Adding a type or changing a project's type (owner only, by definition).
- Letting GitHub merge on its own (`--auto`), or merging without a pull request.

## Left to the builder
- The settings file's exact keys, and how the window edits them (a later visual ticket if wanted).
- Notice wording within decision 12.
- How docket caches the factory's type table.
