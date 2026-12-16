# sk-pif — one-run design publication

Commit `0fdc946c3af982337c59a47acb329cd5a8c71827` on `fix/sk-pif-one-run-design-publish`. No push or PR. No child terminals. Only the pre-existing untracked `.pi/` remains.

`Captured:` pins the selected base and the build tip before publish. After merge and document commit, publish compares that tip with the final commit outside `builds/` before running gates. Reordering alone would still invalidate a pre-publish capture. A product difference stops publication and prints the exact new `Captured:` line. Push still verifies the final tip, base, approval and body. One line of `skills/dispatch/closeout.md` updated.

## Evidence

Scratch CLI tests failed first: the work-branch example passed gates then failed at push; the product-changing merge reached the sentinel failing gate instead of asking for recapture; retry after a failed gate rejected the original line. All now pass. The one-run test checks both merge parents, final report on the bare remote and exact posted body. The product-change test checks no remote feature branch, refusal again on retry, and success after correcting the line. Existing unmarked publish tests remained green.

## Standards

No findings. Kept the publish step table, stdlib and existing CLI test seam. No records changes.

## Spec

No findings against sk-pif and the brief, reviewed from `77e3ec486f0461efccde83e93416ef52a3081d03`. Work-branch selection is unchanged. No arbitrary older commit is accepted on a fresh publish.

## Risk

Retry risk addressed: publish reruns preflight rather than restoring a step index. The existing worktree-local pending marker remembers the selected base, final tip and capture tip after a clean comparison. A retry requires that exact base and final tip and repeats the diff. Empty legacy markers grant no exception. Proof level 4: scratch git CLI tests including gate retry and product refusal; focused run `Ran 9 tests in 9.347s — OK`. No open review findings. The tests use fake gh, not a live forge.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 264 tests in 120.812s, OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 264 tests in 119.760s, OK.
- Same Python 3.9 command with `-s scripts`: Ran 5 tests in 0.236s, OK.
- Main checkout `docket check`: valid, no errors, 28 legacy skipped; unrelated warning `sk-0va: claimed, nothing running`.

Remaining: coordinator verification, publication and ticket close-out. No browser or Try it required.
