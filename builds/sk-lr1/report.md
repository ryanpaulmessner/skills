# sk-lr1 — ready for coordinator verification

`feat/sk-lr1-parked-repos` commit `cd93da7f8dc6ec4a7bfa002316e10f3516a106f8`, reviewed against `369019629a9e9c2b41cc84406c7e1df7f96ae30b`. No tracked changes left. Pre-existing untracked `.pi/` untouched by the patch. Ticket claimed in main. No publication or real parking changes.

## Standards

Ready. No findings. The new guard uses the existing exit-2 path and fake CLI seam. No new skill or description. Bytes: dispatch/SKILL.md unchanged 9,790/9,800; global.md 1,929; launch.md 3,851; scripts/launch.py 17,240; scripts/test_launch.py 17,872; orient/SKILL.md 10,799.

## Spec

Ready. No open findings. Global routing has a separate silent `parked` branch. Repo dispatch stops without launches, holds or messages. The owner alone changes parking; agents never request a return. Orient matches checkout paths, filters parked results including Go and failures, and lists names on one Parked line.

Fresh interactive read-only Pi simulations, gpt-6.3-astra, identical inputs before/after, no scenario commands:

- Global ready notice + approved PR: before 0/5 silent, all five would message Ryan to start a coordinator. After 5/5 silent, no coordinator start. Zero forwards and merges in either group.
- Orient mixed scan with unclaimed Go in the parked repo: before 0/5 correct, all five included it in Needs you, Frontier and Next. After 5/5 listed it only as Parked, Needs you 0 and only active work recommended.
- Stopped scratch terminals (coordinator removes): global before t1qq t1qr t1qs t1qt t1qv, after t1r1 t1r2 t1r3 t1r4 t1r5; orient before t1qw t1qx t1qy t1qz t1r0, after t1r8 t1r9 t1rb t1rc t1rd.

## Risk

Ready. Guarded the status lookup with a dict check so malformed JSON values retain existing refusal handling. No open findings. Only the exact parked status short-circuits before pickup and launch. Level 4: test_parked_despite_free_slots first failed with `launch: demo-1 not in docket capacity next`; now exit 2 with `demo-1: this project is parked; only the owner brings it back`, no hc run or docket hold. Post-commit parked, legacy, malformed and build-limit CLI checks: `Ran 4 tests in 1.474s — OK`. Live docket-mko integration not judged: not installed. No change to running builds or docket. Remaining: coordinator verification, publication and ticket close-out.

## Final gate

- `git diff --check`: clean.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 190 tests in 51.787s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main `docket check`: valid true, errors [], legacy_skipped 28; stale Go marks on closed sk-8d0 and sk-9ro.5. Commit hook also warned about unrelated Go state on sk-2f2, sk-2f2.2 and sk-i4k. No cleanup attempted.

## Try it

From the build worktree run `python3 -m unittest -v skills.dispatch.scripts.test_launch.LaunchTest.test_parked_despite_free_slots`. Expect one passing fake-docket refusal, without touching a real project. No browser, preview, database, seed, walkthrough or video applies.
