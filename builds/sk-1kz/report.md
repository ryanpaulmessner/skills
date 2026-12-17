# sk-1kz — One action per owner ask

Branch `fix/sk-1kz-one-action-per-ask`, commits `7a249c6` (CLI/tests), `f08e449` (guidance). No push. Worktree has only the pre-existing untracked `.pi/`.

`retire --keep` checks all target tickets for both kinds of open ask before editing any. Exact retries reuse IDs (including legacy question titles); conflicts exit 2 naming the ask. An owner hold’s generated step is excluded when replacing that hold. Owner forms release that hold, create or reuse one ask, print its ID and note the reason. Question title and ask use `--question`, not `--keep`. Per t75 the final status distinguishes waiting on the owner (IDs) from dependency holds. `--waits-on <ticket>` still holds.

## Evidence

Fake-docket CLI red: 11 failures across 13 focused tests including duplicate holds, coordinator text in title, missing notes and conflicts returning 0. Intermediate refusal exposed status already changed; moved checks before updates across all targets. Green: 14 focused tests including secondary-ticket refusal.

Fresh interactive read-only pi sessions (requested model/flags), same prompt before and after, no scenario commands. Decision: merged build needs daily vs weekly digest choice. Before 5/5 expected two owner records (question + hold); after 5/5 exactly one question, no hold or step. Independent fact: phone version under Settings > About, no question fits. Before 3 untargeted holds and 2 steps; after 5/5 one owner hold with an instruction, e.g. “Open Settings > About on your phone and tell me which version appears.” All stopped via hc kill; coordinator removal: before t1ps t1pt t1pv t1pw t1px; after t1q6 t1q7 t1q8 t1q9 t1qb.

## Standards

Reviewed against 70a7b251f567cfd4b892d930dae316c62c4aa8d5. No outstanding violations. Existing closeout plan and ticket dependency branch retained. Guidance uses observable predicates and a positive instruction format. Dispatch still covers each-turn asks and chat links, PR exception, capacity, Go preservation, no stage or owner flag required, wake recheck and release before launch even in next, configured targets/refusal/settled closure, primary labels, untargeted waits and stale-hold direct checks. Only superseded duplicate-action instructions removed.

## Spec

Fixed the misleading “open on hold” summary with t75 authorization. No outstanding requirements. Docket itself (docket-s1m) and browser checks out of scope. Installed step list and active questions were empty at inspection; historical hold step sk-s-hold-sk-d3m-1797208802538983485 confirms ID format and null copy. No live owner writes.

## Risk

Level 4 CLI proof with fake docket: same/cross-kind conflict tests assert exit 2, existing ID and no creation; note failure retry asserts only one step creation. Secondary ticket refusal prevents partial asks. No other owner_ask callers or status consumers found in skills. Residual: separate docket commands assume one coordinator; no atomic guarantee against concurrent writers. A failure after release but before creation requires rerunning; retries after successful notes may repeat a ticket note, not an owner action. No Critical or Important findings open. Cheapest pre-merge check: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k keep`.

## Final gate

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 175 tests in 88.389s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. Dispatch SKILL.md 9,775 bytes; tickets 7,092.
- `git diff --check` against base clean. Main `docket check`: valid true, errors [], legacy_skipped 28; warnings stale Go on closed sk-8d0 and sk-9ro.5; claimed, nothing running sk-iby, sk-u5m, sk-v52.

Remaining: coordinator integration/publication; watch adjacent edits from sk-iby, sk-u5m and sk-v52. No preview or recording applies.
