# sk-nda.8 / sk-nda.9 — build report

Branch `feat/sk-nda.8-self-closeout`, base `191fbb68837ee6b6196ce58869cd36c1ee470985`. Commits `b9ff610e4da16d5a2b8d4de6ef95912b05f48698` and `cb9fe5048d4ae10e6d97ec0d3129a4e7cc67b340`. Only the pre-existing `.pi/` is untracked. No push, PR, merge, live close-out or test terminals.

## Changes and evidence

- `launch.py prepare <ticket> --self --name <name> --branch <type/ticket-slug>` prints the worktree and records `Author: coordinator`. No brief, start, report or terminal. Publish still checks the body and gates. Retire still checks merge, approval, branch ancestry, clean tree and previews.
- `docket doc path … --next` on sk-t9u.2 returned `report-r2.md` but unsuffixed `loop.md` and `pr.md`. Launch uses the report round for those names too, advancing past reportless self rounds. Start and close-out select the latest loop. The integration test compared every original document byte-for-byte after publishing a second change.
- Retire handles all `Tickets` with the same reason unless `--only-primary`. Publish and retire use the primary ID. Successful steps print target and result; publish keeps the URL and owner line. A failing command shows its captured stdout and stderr.
- A corrected body is committed, gated, pushed and applied to the open PR. A worktree-private Git marker preserves the pending edit across failures. An unchanged rerun leaves GitHub-only edits alone.
- Updated `skills/dispatch/{launch,closeout}.md`. No SKILL.md change.

CLI tests used temporary Git repos and a bare origin with fake gh, hc, docket and devserve. Red observations included unknown `--self`, missing Terminal on self publish, refusal to reuse a ticket, missing secondary close, raw child output, stale PR body, and a lost edit on retry. Missing Terminal on a regular build already refused at baseline; the new exact refusal assertion failed on the baseline because it lacked the ticket target. New workflow cases use launch.py to generate the records.

## Standards

Reviewed against AGENTS.md and code-review baseline. Fixed the executor skip in `closeout.py` by filtering the retirement plan after the guard so steps and failure summaries agree. The pure step remains unchanged. No open Important or Critical findings.

## Spec

Fixed missing retry coverage and self-retirement failure output. Exact success lines, failing diagnostics, close/keep/only-primary, and exactly one edit/no create on correction are covered. Live acceptance remains with the coordinator. Browser checks not applicable.

## Risk

Fixed two risks: whitespace in a single `--also` argument could expand into more tickets on retirement; comparing remote text alone could overwrite a later human PR edit. Both reproduced before fixes. Level 4 proof: CLI tests exercised old `Ticket` and launch-written `Tickets` records, checked no hc calls during self close-out, and verified an unstarted build still refuses retirement. The retry test fails a gate after the body commit and checks that the next publish sends the corrected bytes. No outstanding Critical or Important findings. Declined to judge live forge and Herdr behavior from mocks.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 111 tests in 18.586s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors.
- `git diff 191fbb68837ee6b6196ce58869cd36c1ee470985...HEAD --check`: exit 0, no output.
- Main checkout `docket check`: `{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-8d0; owner can run docket check --clean-go --owner","stale go mark on closed ticket sk-9ro.5; owner can run docket check --clean-go --owner","sk-nda.9: claimed, nothing running"]}`.

## Remaining live checks

Coordinator: verify a real retire reads as about ten lines and publish/retire a real coordinator-authored change before closing sk-nda.8. This build itself is not a self change. Use `--only-primary` or keep tickets open if their evidence differs. No new tickets filed.
