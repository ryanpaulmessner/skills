# sk-il7 — Design round retirement

Branch `fix/sk-il7-design-round-base`: `b91c868` implements the history check, CLI regressions and launch guidance. `353caddb79f8eaef2d5d17d4e521c841599b9205` merges main (#92) cleanly. No push, PR, or scratch terminals.

## For docket

The recorded base must be an ancestor of the prototype tip and reachable from the default branch or a fetched origin branch other than the prototype’s own.  
Retirement can discard round descendants and local merges, but incoming merge parents must be protected by those same refs.  
Fetch failure or unprotected work stops retirement; push the base or missing source branch or ask. `--discard-design-branch` skips image proof only.

## Evidence

`python3 -m unittest discover -s skills/dispatch/scripts -k round_from_unmerged` reproduced exit 2, `unsafe design round base`, because the old check required the look tip to be in main. With the change, a worktree created from origin/look, prepared, merged with origin/viewer, then committed and backed by a pinned pr-assets PNG retired without discard. Both worktree and local branch were gone.

Replayed all four new tests with the original closeout.py in a temporary copy: four expected failures. In particular, the old CLI exited 0 on both a local-only merge parent and a broken fetch refspec. The new CLI refuses before teardown, names the unsafe commit, and refuses a local-only base with and without discard, including when the prototype's own remote is its only backup. Focused `-k round`: 13 passed.

## Review against b505d5310d986a12039ec4a20b1ba60302453363

- Standards — Ready. Existing CLI seam and retirement state machine retained; history checks isolated to mockups. No fixes or open findings.
- Spec — Ready. The brief supersedes the ticket’s proposed discard override. Only the Design round launch bullet changed relative to main; closeout step 3 already limits discard to image proof. No open findings.
- Risk — Ready. The unsafe deletion found on the baseline is fixed by checking all unprotected commits and incoming merge parents before cleanup. Fetch prunes stale origin tracking refs. Real Git tests cover deletion, refusal and reused-branch preservation. Retry pinning, compare-delete and image proof untouched. No open findings. External ref changes after the check are outside the snapshot guarantee.

## Final gates

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 228 tests in 93.055s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `docket check` in main: `{"valid":true,"errors":[],"legacy_skipped":28,"warnings":["sk-10a: claimed, nothing running"]}`.
- `git diff --check main...HEAD`: clean. Only the pre-existing untracked `.pi/` remains.

## Remaining

Coordinator owns publication and ticket close. The docket coordinator must rerun `closeout.py retire docket-u7y --design-round` after rollout. No live docket worktree was touched.
