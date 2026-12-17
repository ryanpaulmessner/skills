# sk-1el — live design approval and marked publication

Fixture build verified on `feat/sk-1el-design-record` from `550541d763fb602c37dd0fc11466068f7e1f3a5c`. Local only:
- `58970b0bbfcba3aad04b97e7b24f583ee1d3129a` — launch, publish, CLI tests.
- `096b2a4cb6fdb25c26f00cdda5d0fa49e15f27f8` — planning, brief, launch, closeout and PR instructions.

`launch.py:check_approval` checks main-checkout labels and reads each marked ticket's live question for start, self preparation and publication. Repeated Design lines preserve multiword options. No history, epic fallback or cached verdict. Closeout checks declarations and selected changes in rendered Markdown, compares full base and head, rechecks after gates before push and reads approvals again before posting the checked body. Marked builds must merge the current base and commit their report before final captures: committing pr.md itself would invalidate its head. Unmarked documents still follow the original path.

## Evidence

- TDD at the CLI: 19 initial launch failures (including marked None actually creating a self worktree); 2 initial publication failures. Additional red case: a second empty Design declaration slipped through. Fixed and reran all six focused design tests OK. Scratch git and fake docket, hc and gh; no real questions, picks or publication. Verified two selected changes, stale approval during gates, changed body during gates, unchanged reviewed SHA on the remote and exact body at fake gh.
- Five fresh interactive read-only pi sessions per version: read only the local to-tickets skill and simulate making a toolbar rename buildable given an approved spec and free capacity. Before **0/5** labelled design and asked a pictured design question; all five used generic accept-or-pick on images. After **5/5** labelled design and used a ticket design question with pictured options and checked design_approved; none skipped or used a plain confirm. Used a conditional plus ordered recipe, not scenario wording. Stopped with hc kill: before t1w5 t1w6 t1w7 t1w8 t1w9; after t1wf t1wg t1wh t1wj t1wk. Removal left to coordinator.

## Review against base

- Standards: ready. Shared lookup uses the existing runpy boundary. Guards on existing lifecycle, no new workflow or description changes. Marked publication requires markdown-it-py (tested 4.2.0, documented in closeout.md); missing parser fails closed without affecting ordinary builds. Confirm availability on other coordinator machines.
- Spec: ready against fixtures. Fixed duplicate Design handling. The full spec adds Captured and revision checks beyond the ticket summary. No open Critical/Important fixture findings. Docket implementation and real rendered image review not judged here.
- Risk: fixed the self-referential commit hazard and mutable body race by keeping marked bodies out of the reviewed commit and posting a private snapshot. Verified reopened approval and body edits during a gate prevent push. Git, gh and docket are not one transaction; the pull-side live recheck still matters. No change to merge permission.

## Contract readings for docket-gkh

- Ticket show is flat `id` plus string-array `labels`; question show flat `id`, `ticket`, `kind`, `status`, `answer`, `proposal`, `approved_option`, `design_approved`. Strict boolean true, single exact pick. Docket owns replay and image binding. The spec defines `design_options[approved_option]` keys, so no missing field in the contract or one-pair fallback: malformed/missing mapping at publication refuses. Change names are safe single path segments. Verify against installed CLI.
- One plain space-separated line per marked ticket, option is the remainder. Repeated `- Design:` fields in loop.md are identifiers, not saved approval. Either None spelling is accepted. Legacy without a line uses the recorded brief if present, otherwise warns. Existing Go/capacity checks apply to primary `start`; `--also` and coordinator self preparation keep their existing scheduling semantics.
- Tickets line uses whitespace-separated exact build IDs once each, any order. Plain top-level declarations, Change | Before | After table with one image per cell, repeat rows for more states. Same-repo PNG URL checked via gh repo view, ticket/change path, 40 lowercase hex, distinct pair and no proposal reuse. CommonMark plus tables, not arbitrary HTML or all GitHub extensions. Title meaning, diff scope, image availability and content stay publisher checks per pr; branch association and the Approve card belong to docket. Script does not fetch images.
- BASE is advertised origin default tip, HEAD final reviewed worktree commit. A changed head after merge/report commit requires recapturing and retrying, not substituting hashes. Marked republish sends the checked body again, including on an existing PR.

## Final gate

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 210 tests in 61.391s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `docket check` in main: `{"valid":true,"errors":[],"legacy_skipped":28}`. `git diff --check` clean. Only pre-existing untracked `.pi/`.
- Bytes: dispatch SKILL.md 9790 (unchanged), brief-template.md 5508, launch.md 4464, closeout.md 7918; SKILL.md flow 6346, implement 6561, pr 6756, tight-spec 8864, to-tickets 8043. Scripts launch.py 20485, closeout.py 34171, test_launch.py 22041, test_closeout.py 46486.

## Remaining

No browser or user-facing app change. Keep sk-1el open for the real acceptance. Do not merge before docket-n63 and docket-kln are installed. Coordinate docket-gkh contract test and docket-nf6 owner-picked real handoff. No push, PR or merge from this session.
