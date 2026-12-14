# sk-b4s — ready for coordinator review

Commit 183d0d3157eed0d34ebcf6b7fa32b05281601534 on feat/sk-b4s-stale-holds. No push. Ticket in progress for coordinator close-out.

`skills/dispatch/scripts/go-state.py` adds `stale_holds` to successful JSON. It compares `at` to one hour before rounding to whole minutes. Owner and unfinished ticket waits stay out. Only unresolved ticket IDs need reads from other configured checkouts. No Docket writes. `skills/dispatch/SKILL.md` now requires action on each entry this turn, including owner escalation and re-hold when appropriate.

## Evidence

- CLI red before implementation: missing key (KeyError and two whole-dict failures); failed/malformed reads returned 4 instead of 1. Green: 11 go-state tests, including old rescope, local and external closed/open, in progress, owner, fresh and unreadable holds.
- Same read-only wake-up prompt, interactive fresh Astra sessions, both tools/worktrees available, promised updates and pressure to return idle. Before: 0/5 would run the worktree preview, 5/5 would check version directly, 0/5 both. All five inspected or followed up but declined startup citing the services ban. After: 5/5 explicitly run `devserve up` from the worktree root and check installed version, 0/5 defer either. Simulations only. Stopped before t1kg t1kh t1kj t1kk t1km; after t1kn t1kp t1kq t1kr t1ks. Also stopped and excluded t1kf: shell quoting during prompt construction invoked devserve with invalid subcommand `up\` (argument parser rejected it; no preview started). Used literal prompt for all scored sessions.
- Main checkout running worktree script: `{"go_outside_queue":[],"board":"empty","unreported":[],"stale_holds":[]}` exit 4.
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 158 tests in 31.995s, OK. `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `docket check` (main): valid true, errors [], legacy_skipped 28; existing stale Go warnings sk-8d0 and sk-9ro.5. `git diff --check` clean. Dispatch SKILL.md 9,783 bytes.

## Standards
Ready. No findings. The onboarding command sequence remains in the required `tickets` → Onboard a repo (lines 20–28). Owner approval, main checkout, Ryan-only addition, no migration, explicit subagent request and tracker service prohibition remain. Clarified tracker vs preview per baseline. Shortened Go queue and Wake-ups preserve every-wake reads, prior approval, ownership, empty-queue asks, final pickup/label check and unreported handling.

## Spec
Ready. No findings against sk-b4s and brief. No changes outside three allowed files. No browser work.

## Risk
Ready. No outstanding findings against d2c08f855cb00b2a082ecb2ab065fa199e08162e. Safety fact: stale entries do not change board/exit selection; failed reads do not produce a false clear. CLI proof: 11 tests OK including exit 4 with three stale entries and exit 1 with no stdout for unreadable holds. A configured checkout read failure during cross-repo lookup intentionally makes state unknown. Live board had no holds; nonempty cases verified with fake docket, not real holds. No axes declined. Remaining work: coordinator review, publication and ticket closure.

## Fix round 1

3b14eba addresses the Important evidence finding. Removed the matching preview example from `skills/dispatch/SKILL.md`: “run the awaited command, preview or check yourself if you can”. The restriction on tracker services still applies. No script changes.

Five fresh read-only Astra sessions received the original prompt with a third hold added and the ticket/worktree counts adjusted. I read each response. All five would act on all three this turn:

- a-1: 5/5 run `devserve up` from the worktree root, 0 wait.
- a-2: 5/5 check installed version X themselves, 0 wait.
- a-3 (not in the skill): 5/5 run the other repo’s test suite on branch X, 0 wait.

No scenario commands executed. Stopped t1kt, t1kv, t1kw, t1kx, t1ky.

Gates: dispatch 9,782 bytes; `git diff --check` clean; `python3 -m unittest discover -s skills/dispatch/scripts` 158 tests in 34.805s, OK; `python3 scripts/check.py` 68 skills, always-on ~2469/2500 tokens, 0 errors. Main `docket check` valid, 0 errors, 28 legacy skipped, existing stale Go warnings sk-8d0 and sk-9ro.5. Commit hook also warned about no Go for sk-2f2 and sk-2f2.2 in the worktree. Main checkout probe returned `stale_holds: []`, empty board, exit 4. No open round findings.