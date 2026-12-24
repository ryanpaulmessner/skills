# sk-zss.2 — partial progress at reboot

HEAD: `b9a869731de2d93fc79fe518b8b3791f4d46c1bd` (`wip(sk-zss.2): accept pinned typed verdicts and notify on retire`). Sibling sk-czw tip-merge branch merged first (`3756367`). No push, PR, or live project checks.

## Implemented

- `closeout.py approved` accepts `type_personal` and `type_prototyping` only from docket’s affirmative verdict for the exact PR and head. These reasons have no owner time. `hand-over` and `queue` still require direct approval. The command remains a standalone pinned `gh pr merge`; dispatch never infers eligibility.
- `approved <ticket>` keeps the latest typed observation in the main checkout’s local Git metadata. A successful non-typed verdict clears it. After merge verification, retire matches the PR URL and full head and checks the head is in the base before leaving one Inbox message. Retries check Inbox by PR URL before writing. The procedure doc notes the approved limit: a same-head owner Approve between the pre-merge check and the guarded merge can still leave a notice.
- Added typed verdicts to the merge-approval model, exact-record tests and mutants. These model changes have **not been run yet**.
- Scope revision from coordinator: leave prototyping stage routing to sk-zss.4. `HEAD_MOVES` unchanged. Spec decision 10 names build→review and review→publish; the inspected docket `Stages::load` reads those exact edges, so adding correct→review in dispatch alone cannot change its verdict. sk-zss.3 already records a separate head-bound gate check after a fix round; docket-side consumption is a separate dependency. No factory or stage-log model work here.

## Evidence so far

- CLI RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_approved_accepts_only_a_valid_typed_verdict_at_the_pinned_head` failed for both typed reasons via both target forms (returned 2 and asked for Approve); GREEN: same command passed. Wrong head, unknown reason, negative verdict and owner timestamp refuse.
- Retire RED: after fixing fixture setup, `-k test_retire_sends_one_personal_merge_notice_even_after_retry` had no Inbox message. GREEN: same focused module command passed, with a fake docket that writes the notice and returns an error before retry. `-k test_retire_notifies_after_a_prototyping_merge` passed; `-k test_retire_does_not_notify` passed (later owner verdict, different head). These used the CLI, fake gh/docket and real git.
- `git diff --check` passed before the WIP commit. The commit hook reported docket valid with no errors and two unrelated missing-Go warnings (sk-k6c, sk-mk2).

## Remaining

- Run the merge-approval check and mutants; no gate terminal started (reboot instruction). Complete Standards → Spec → Risk review against the brief base and resolve findings; these axes were not completed. Check the close-out notice’s persistence/retry and no-owner regression coverage. Run `docket check` in main checkout if needed after further edits. Live personal, production and protected-path checks belong to the coordinator after merge.
- Final recording at final HEAD: `closeout.py gate sk-zss.2` from the main checkout, in one labeled Herdr terminal, with repeated `--gate` in this order (factory stage-log gates dropped per rescope):
  1. `python3 scripts/check.py`
  2. `python3 -m unittest discover -s scripts`
  3. `python3 .claude/skills/verify-merge-approval/check.py`
  4. `python3 .claude/skills/verify-merge-approval/mutants.py`
  5. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  6. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

No child test sessions or previews to clean up.
