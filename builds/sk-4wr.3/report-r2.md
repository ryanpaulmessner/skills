# sk-4wr.3 round 2

Commit `9cf9d6924a3304a4b641d18e5b5507765502e183` on `feat/sk-4wr.3-pi-turn-end`. Only `pi/house-guard/test.ts` changed. Moved removal of the caller's `HC_TERMINAL_ID` from the merge fixture to suite setup. Explicit role tests use a dedicated fake `hc` with the installed shell guard. No real terminals launched or labelled. `live.py` already constructs an environment without the ID. No production change.

## Reproduction and gates

Before editing, a fake `hc get` with a live coordinator launched outside the scratch checkout reproduced all nine publish failures (five pushes, two hc removals, docket close and hold). Exit 1, `9 FAILED`; 11 caller lookups and four t7 lookups. During development the merge fixture's fake docket masked role checks; isolated the fake hc in its own directory.

Final `nice -n 19 node pi/house-guard/test.ts` results from the worktree:

- `env -u HC_TERMINAL_ID`: exit 0, `all ok`.
- Fake hc first on PATH, `HC_TERMINAL_ID=t992`, ticket label sk-4wr.3: exit 0, `all ok`.
- Same fake hc, `HC_TERMINAL_ID=t991`, coordinator with different launch cwd: exit 0, `all ok`.

No external fake hc calls after the fix. In all three runs the suite's own fake hc produced `ok   allow bash docket close demo-1 --reason done ticket terminal` and `ok   block bash docket close demo-1 --reason done coordinator outside checkout`.

`nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`. Main checkout `docket check`: valid, no errors, legacy_skipped 28. `git diff --check` clean for ticket paths.

## Standards

Reviewed ticket changes against `b2434b2d4bdd4f8a9455372321b049a0097e4345`, excluding unrelated merged main and publication records. Important fixture isolation finding fixed at suite setup; no open findings.

## Spec

Three requested caller environments passed. Explicit roles are confined to final role tests. No open findings.

## Risk

The three runs prove inherited identity no longer reaches hooks, while paired allow/block cases prove the installed guard still recognizes explicit identities. No edits to production, shared configuration or live roles. Real coordinator publication remains for t75. No push, PR or ticket edits.
