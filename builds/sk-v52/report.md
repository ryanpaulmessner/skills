# sk-v52 — ready for coordinator verification

Commit `63bc7ad5577553de5a99e9e453b3eb40d34baec6` on `feat/sk-v52-finished-epics`. No push, PR or real ticket close. Ticket claimed in main.

`docket list` is not a command here. `docket ls --json` includes closed rows and parent IDs (112 rows, 61 parent links at probe). Wake-up reuses that snapshot without additional calls. Retire reuses `show` and takes one post-close snapshot for all affected parents, none for parentless tickets or retries. It prints information only. Step 7 tells the coordinator to close with README review and records PR or file and describe missing work this turn.

## Evidence

- RED: go-state returned 4 instead of 0 and both whole-object checks lacked the key. Retire omitted `finished_epic x-0: all 2 children closed`. GREEN: both CLI suites pass, including retry, open sibling, no parent and lookup failure.
- Same simulated handoff wake, otherwise idle with one finished epic, interactive read-only fresh pi sessions, no scenario commands. Before: 4/5 would close after review; t1n9 considered the field unknown and would only recheck. After the conditional pointer: 5/5 explicitly chose README review and closure with records PR or filing and reporting the remaining child. None called it empty in either set. Ran both groups before changing production scripts.
- Stopped before t1n4 t1n8 t1n9 t1nb t1nc and after t1nm t1nn t1np t1nq t1nr with hc kill. Tests t1nv exited 0. Removal left to coordinator.

## Standards

Ready. Reviewed `88af1fb7966c221837c4541ff8b7aa72f90d1299...HEAD`. Six scoped files; no state machine reordering. SKILL.md 9,783 bytes (+1): Wake-ups retains read-not-authority, reapplies both queue checks, treats unreported as reports and leaves stale holds unchanged. No outstanding findings.

## Spec

Ready. Nonclosed epics including deferred require at least one child and all closed; they count as work. Retire never closes the parent. Both triggers reach step 7. No outstanding findings. Docket UI excluded per brief.

## Risk

Ready. Additive JSON field; existing exit precedence retained. During implementation the fake parent row without a parent key exposed a lookup failure; fixed by optional parent lookup. `test_failed_epic_lookup_does_not_interrupt_retire ... ok` proves an unavailable post-close snapshot warns without interrupting cleanup. Next wake independently recomputes the list. No open findings.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 162 tests in 49.017s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `git diff --check` clean.
- Main `docket check`: valid true, errors [], legacy_skipped 28; pre-existing stale go warnings sk-8d0 and sk-9ro.5. Worktree commit hook also warned about sk-2f2, sk-2f2.2 and sk-i4k marks; no changes to marks.

## Try it

From the main skills checkout run `python3 ../skills-epicdone/skills/dispatch/scripts/go-state.py`. Observed `{"go_outside_queue":[],"board":"empty","unreported":[],"stale_holds":[],"finished_epics":[]}` (expected exit 4). No app or browser involved.

Remaining: coordinator publication and ticket closure. Preserve sibling output keys and recheck byte cap on integration. Only pre-existing untracked `.pi/` remains.
