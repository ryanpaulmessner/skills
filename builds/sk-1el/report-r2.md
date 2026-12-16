# sk-1el round 2 — standard-library publication reader

Merged main (`5ef47fe`) first in `8df256199c45cec8a2437d344591d02b8002424f`. Local fix `dae448f378ba2cf72c09774cb7c6dd1bdfa032a8`. No push or PR.

## Review

- Standards: resolved the Important portability finding. I mistook a locally available Markdown parser for a portable dependency. Removed both imports and the closeout.md requirement. `test_closeout.py` now runs closeout with `python -S` so a site-package dependency fails on this machine too. No matches for `markdown_it` or `markdown-it-py` in skills/dispatch. No work Mac access; verified without site packages here.
- Spec: the reader follows the fixed PR template, not general Markdown. Skip backtick and tilde fences including example headings. Read plain top-level declarations only, exclude list and quote continuations and nested headings, require a contiguous three-cell pipe table with header and separator and one image per capture cell. Refuse HTML blocks/comments, unclosed fences and malformed tables with the template rule. No new approval or evidence exceptions.
- Risk: existing approval, SHA, URL and snapshot checks unchanged. Only marked bodies use the reader. CLI regressions initially showed the previous parser accepted extra cells and indented fields; a second red run caught lazy quote continuation and nested heading cases. Added malformed/missing cells, two images, fenced image row, unclosed fence, nested/indented declarations and a valid body containing a fenced example. No Critical/Important findings open for this round.

## Verification

- `nice -n 19 python3 -S -m unittest test_closeout -k design` in skills/dispatch/scripts: 3 tests, OK.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 210 tests in 60.514s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 docket check` in main: `{"valid":true,"errors":[],"legacy_skipped":28}`. `git diff --check main...HEAD` clean. Only pre-existing untracked `.pi/`.
- Bytes: skills/dispatch/closeout.md 7894, scripts/closeout.py 34914, scripts/test_closeout.py 47800.

No scratch terminals or user-facing app change this round. Original Docket integration and owner handoff remain pending as in report.md. Coordinator owns publication and any lesson ticket; the regression check for this incident is in place.
