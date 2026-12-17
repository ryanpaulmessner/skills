# sk-bw6 — Ready for coordinator verification

Commit `8df01da0d0353ce01ea537be590c87bb881fd917` on `test/sk-bw6-branch-rule-tests`. Only `pi/house-guard/test.ts` changed. The existing temporary Git repo gets a `docket.toml` with prefix `demo`. Four same-name push refspecs go through `expect` → `check` → the real hooks. No remote or actual push. Baseline: `all ok` (exit 0).

## Vacuity checks

Ran `node pi/house-guard/test.ts` four times, inverting only the new verdict each time, correcting it before adding the next. Each run exited 1 with `1 FAILED`. Output excerpts:

```text
FAIL allow git push origin feat/search:feat/search
BLOCKED: branch "feat/search" names no ticket. This repo uses docket: put the ticket id in the branch name, for example docs/demo-abc-short-name, so the pull request is tied to its ticket.

FAIL allow git push origin feat/other-123-search:feat/other-123-search
BLOCKED: branch "feat/other-123-search" names no ticket. This repo uses docket: put the ticket id in the branch name, for example docs/demo-abc-short-name, so the pull request is tied to its ticket.

FAIL block git push origin feat/demo-123-search:feat/demo-123-search

FAIL block git push origin pr-assets:pr-assets
```

## Standards

Ready. Reviewed `8706bd536628df1b4098380d92c62c229132455d...HEAD`. Uses the existing fixture and assertion style; no duplicate policy logic. No findings fixed, open or declined.

## Spec

Ready. All four ticket cases covered. Both refusals require the ticket diagnostic, not just any block. No findings fixed, open or declined.

## Risk

Ready. Only the temp repo gets config. No shared config or hooks changed. Level 4 proof: the full suite below exercises `check` with the fixture prefix and passes later commit and merge checks twice. No findings fixed or open. Actual remote pushes excluded by design. Cheapest pre-merge check: rerun the Node suite.

## Final gates

`node pi/house-guard/test.ts` twice on the commit, both exit 0, matching excerpts:

```text
ok   block git push origin feat/search:feat/search names no ticket
ok   block git push origin feat/other-123-search:feat/other-123-search names no ticket
ok   allow git push origin feat/demo-123-search:feat/demo-123-search
ok   allow git push origin pr-assets:pr-assets
all ok
```

`python3 scripts/check.py` exit 0: `68 skills, always-on ~2468/2500 tokens, 0 errors`

`docket check` in main exit 0: `{"valid":true,"errors":[]}`

No build work remains. Coordinator owns verification, ticket closure and publication. Pre-existing untracked `.pi/` left untouched.
