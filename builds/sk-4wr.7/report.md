# sk-4wr.7 — close-out records

Branch `feat/sk-4wr.7-closeout-scripts` in `~/dev/utils/closeoutrecords`, reviewed against `3cf1a5554677fbb079008be4f261988574206150`.

- `73d496e74195742c250887708ef8c4c6bb000432` — gate receipts, fresh approval checks, install plan, CLI tests and `skills/dispatch/closeout.md`.
- `ac2281349e894e8aaa5261c53993465ea5dd65b9` — check the replacement receipt on second publish.

`publish` invalidates the previous receipt on gate rerun and atomically writes `builds/<ticket>/gates.json` after all supplied commands pass on the combined tip. The coordinator supplies every repo and ticket gate and runs publish in the background. `approved <ticket>` compares the receipt to the fetched base and GitHub base/head, checks GitHub checks and the live docket approval, and prints the explicit repo and pinned head. It never runs the merge. `--pull` still supports records without a build receipt.

`install <ticket>` verifies the merged PR and main checkout ancestry. A tracked `.agents/closeout.toml` declares `target` and `install` strings; skills declares none. `install.json` records the actual checkout commit, target, time and exit (null while uncertain). A failed command leaves the ticket open and retains both output streams in a numbered local gate log. No automatic retry.

## Standards

No open findings. State-machine-skeleton: extended PLANS with check_install → install using the existing step/executor. No owner_ask or SKILL.md edits. Python isolated startup checked on both versions.

## Spec

Fixed: the first full run caught the old second-round directory expectation at test_closeout.py:924. The regression now verifies the new receipt names the second tip and gate. No open findings. Scratch CLI tests exercised moved base/head, missing receipt, failed and pending checks, failed gate reruns, open PR, lagging main, absent/untracked declaration, successful install past the merge and failure with preserved output.

## Risk

Level 4 proof: scratch Git and fake forge tests verified the install failure ran once, left status in_progress, retained stdout/stderr and never invoked gh pr merge. Approval tests assert the pinned command is printed, not executed. No open Critical or Important findings. Live GitHub, actual installation and merge were not attempted per brief. The printed command pins only the head; run immediately after the fresh check and recheck before any retry. Background scheduling and completeness of the supplied gate list remain caller responsibilities.

## Final gate output

- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 318 tests in 133.252s` — `OK`
- `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 318 tests in 113.804s` — `OK`
- `python -I skills/dispatch/scripts/closeout.py install --help`: exit 0 on both. `git diff --check` clean. Main checkout `docket check`: valid, no errors, 28 legacy skipped; unrelated warning `sk-4wr.4: claimed, nothing running`.

No child terminals. Only pre-existing untracked `.pi/` remains. No push, PR or merge. Remaining: coordinator verification, publication and ticket disposition. No user-facing work.
