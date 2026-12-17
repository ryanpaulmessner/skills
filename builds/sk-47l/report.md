# sk-47l: linked holds on wake

Commit `f066c6360ea5e962cfc491424305a0b2f3ad2cca` on `fix/sk-47l-linked-holds`, not pushed. Claimed in main. No terminals started. Pre-existing untracked `.pi/` untouched.

`go-state.py` reuses the question and step lists. Open links suppress stale holds and unpublished reports even without a ticket on the ask. An explicitly answered link still present after an hour surfaces as stale. Docket normally removes it on confirmed refresh. Remote or unresolved links stay waiting without a ticket lookup. `other_open_ask` appears immediately in `stale_holds`, with the ask ID. Field names match the report. Added one clause to `skills/tickets/SKILL.md` (7,161 bytes). Dispatch guidance unchanged.

## Standards

Reviewed against `369019629a9e9c2b41cc84406c7e1df7f96ae30b`. Removed a redundant age map before the gate. Snapshot classification only, no new lifecycle. No open findings.

## Spec

Fake CLI red first: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` with `-k linked_holds` exited 1 because the script read the deliberately invalid other repo’s ticket list. With `-k duplicate_owner`, it returned `[]` instead of the named duplicate at age zero. Both green in the focused `-p test_go_state.py` run (22 tests OK), including existing hold shapes. No missing requirements or open findings.

## Risk

Level 4: the fake CLI rejects repeated ask reads and the linked test fails on any foreign ticket read. Real installed docket: ran main and branch scripts back to back from main. Both exited 0 with identical JSON: `board`, `finished_epics`, `go_outside_queue`, `needs_attention`, `stale_holds`, `unreported`. No open code findings. Not tested against a live s1m install by design. Its `other_open_asks` can mark non-owner holds too (`repository/store/holds.rs:135`); as requested all marked holds surface. Confirm coverage before release, especially for non-owner dependencies.

## Final gate

- `git diff --check`: clean.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 191 tests in 89.460s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `nice -n 19 docket check`: valid true, errors [], legacy_skipped 28. Warnings: stale Go marks on closed sk-8d0 and sk-9ro.5; sk-lr1 claimed, nothing running. Worktree commit hook also warned about missing Go on sk-2f2 and sk-2f2.2 and a backlog Go on sk-i4k.

Remaining: coordinator publication and ticket closure. No browser work or live hold changes.
