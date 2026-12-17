# sk-06v — ready for coordinator review

Branch `fix/sk-06v-new-pickups`, base `88af1fb7966c221837c4541ff8b7aa72f90d1299`.
- `add656d2f62efe103c75857f3013c0038795faec` wake state, launch refusal, tests and skill guidance.
- `df92c965c964d2dbf726d49cea5a94b0c17d0bad` keep skipped builds visible despite failed PR reads.

`go-state.py` accepts the three stopped pickups, derives `needs_attention` only from stalled, and emits `skipped` only for affected builds. Either list means work. Unknown pickups still fail. Per t75's clarification, cl2's global `Pull request read skipped.` applies to all stopped rows; named `{id, reason}` skips apply individually. `launch.py start` checks pickup before availability, points to the stalled terminal or a unique live label match, otherwise explains the label lookup. No second launch.

## Evidence

CLI red first: 15 go-state failures including unknown build_error; 4 launch failures including the generic live-label refusal. Regression for a skipped build with a report reproduced exit 1 from gh before the follow-up fix.

Fresh interactive read-only Astra sessions, same simulated idle build wake and first-action question, no scenario commands. Before: 0/5 `hc read`, two `hc get`, three recovery.md first. After: 5/5 `hc read t42`. Neither group launched or reported waiting. Stopped with hc kill, not removed: before t1nf t1ng t1nh t1nj t1nk; after t1nw t1nx t1ny t1nz t1p0.

## Standards

No open findings. Seven allowed files. Tightened queue, capacity, marks and parallelism text; kept every-wake and ready-line coverage, ownership and approval checks, null capacity rules, Go intent, parallel shared-file launches, sibling notices and conflict handling. Dispatch SKILL.md 9,728 bytes. Check combined size with sk-v52.

## Spec

No open findings. Checked cl2 spec table and CLI tests against the brief and t75 clarification. Tested review and wait overrides (including actual `asked`), stopped rows absent from ready, old output, skip handling and refusal fallback. No docket edits.

## Risk

Important, fixed: `go-state.py` called `unreported(tickets)` after classifying skipped rows. A second PR read failure could erase the manual check. Excluded those IDs from automatic recovery; regression green. No open findings. Declined to judge live cl2 integration: not installed and installation prohibited; used cl2 source and CLI fixtures. No other deferred review items.

## Final gate

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 164 tests in 40.781s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. Base-to-HEAD diff check clean.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28, existing stale Go warnings sk-8d0 and sk-9ro.5.
- Main checkout with installed docket: `python3 ../skills-pickups/skills/dispatch/scripts/go-state.py` exit 4, board empty, needs_attention [], unreported sk-4gn/sk-oa3/sk-v52, no hidden marks or stale holds.

Remaining: coordinator publication and ticket close-out. No browser work. Pre-existing untracked .pi/ untouched.
