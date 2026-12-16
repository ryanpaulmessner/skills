# sk-te6 — named design sides

Commit `5c51d0ff9c56f7b86393bc9e80b167601937fd4f` on `feat/sk-te6-named-design-sides`. `git merge main`: already up to date. No push, PR, child sessions or terminals. No implementation work remaining. Coordinator owns publication and ticket closure.

## For docket

`closeout.py publish` accepts one format per question across all changes and options: either non-empty lists of non-empty URL strings, or objects containing only required `after` and optional `before`, each a non-empty string. Empty option objects are allowed except for the approved option, which must have changes. The existing change-name and live approval checks still apply. Missing `after`, extra keys, empty or non-string values, invalid shapes and mixed formats are refused. Publish accepts `before` on any option; docket owns enforcing one shared Before at filing. Every proposal URL, including both sides of unselected options, is barred from either PR capture cell. Only approved change names determine required PR rows.

## Evidence

- Before the fix, `test_named_design_publish` failed at `check_publish` with `invalid change or images for x-1`. Afterward the named publish, legacy publish and named launch tests passed. The new test exercises a shared Before, after-only pick, empty Neither, malformed unselected options, empty selection and reuse of each proposal URL. Two additional in-memory runs of the publish harness passed with no Before anywhere and with Before on the selected later option.
- `to-tickets` now gives a positive filing recipe instead of distinct Before files. `tight-spec` names the sides. Installed docket accepted the exact recipe JSON with substituted pins and returned matching design_options in a temporary Git repo with isolated HOME. Expected warning: scratch repo not registered in the owner window. No real question filed. No fresh agent sessions required. `rg -n 'copy.*Before|Before.*cop' skills` returned only three unrelated security-audit lines.
- Design-round `Image:` lines and retire proof are independent of the format: `verify_images` checks ticket coverage, pin ancestry and nonempty blobs, not options. No change to the brief, launch/closeout docs, PR template or to-tickets references; none prescribe lists. `launch.py` checks the live verdict and pick, not image values.

## Review against dd1403285e7e746f0142e9d4517c3e847152f2fa

### Standards
Ready. No findings. Local validation, standard library only, Python 3.9 verified. Existing tests unchanged.

### Spec
Ready. No findings. Both formats publish, invalid and mixed forms fail, filing guidance matches docket. No change to owner approval or retirement.

### Risk
Ready. No findings. Format tracking resets per question; proposal exclusion spans all options. Reuse of shared Before, unselected After and selected After each failed with `use new pr-assets captures`. Docket's duplicate-filing policy is outside this review. No open or fixed review findings on any axis.

## Final gates

Sequential under `nice -n 19`:

- `python3 -m unittest discover -s skills/dispatch/scripts`: 233 tests in 105.881s, OK.
- `python3 -m unittest discover -s scripts`: 5 tests in 0.219s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 233 tests in 81.156s, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s scripts`: 5 tests in 0.194s, OK.
- Main checkout `docket check`: valid, no errors, 28 legacy skipped; unrelated warning `sk-206: claimed, nothing running`.
