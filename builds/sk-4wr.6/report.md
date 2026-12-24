# sk-4wr.6 — Coordinator claims

Commit `b3d70ba28c9c254b8a672e3d07cb16c9dbff9788` on `feat/sk-4wr.6-coordinator-claims`. No push. No child terminals.

`launch.py start` now claims only build IDs marked `unclaimed` in the pre-launch ready snapshot, once each after native confirmation. Neither resume path writes status. A failed claim names the ticket in stderr and loop.md, continues other claims and sibling holds, then returns 1 without permitting relaunch. Updated the generated brief and one launch.md recovery line.

## Evidence

Fake CLI tests first reproduced missing updates, missing manual recovery advice and the obsolete builder command. Focused reruns passed (4 + 2). The generated brief is tested through `prepare` in test_launch.py. No real sessions or browser checks.

## Standards

Ready. No findings. Existing lifecycle and confirmation gate retained; changes confined to allowed files. Reviewed against `3cf1a5554677fbb079008be4f261988574206150`.

## Spec

Ready for the scoped change. No findings. Confirmed first launch, skipped unrelated/absent/already building IDs, failed startup, live and parked resume, failed claim and generated brief covered. Declined live chat-closed trial per fake-only brief; coordinator owns that ticket-level check.

## Risk

Ready. No blocking findings. `test_failed_claim_preserves_launch_and_sibling_hold` proves the second start refuses and only one hc run occurred despite the partial write. The snapshot and updates are not atomic; this relies on the single coordinator writer. A `needs_design` primary is not `unclaimed` and is not updated. No loop schema change.

## Writer audit (read only)

- `closeout.py:679–763,905–911`: retire runs its own docket commands for status, close, holds/releases, notes, step/question creation or reuse, check and closed Go cleanup. No chat dependency. Records publication is a separate coordinator plan. Retire does not file lessons.
- `brief-template.md:10,15,17,31`: no other mandatory ticket writes found. Offline commands are permitted (notes not explicitly prohibited), but new work and questions go to the coordinator. The report and design artifacts are documents, not ticket mutations.
- Potential conflicting instruction: `verify-before-claiming/SKILL.md:62` routes corrections to `lessons/SKILL.md:38–41`, which directs the caller to file a lesson via `$TICKETS new` and check. No chat intermediary is required, but it does not distinguish builders. Coordinator should file build lessons; left unchanged per scope. `code-review/SKILL.md:51` gives optional document paths, not a ticket note command.

## Final gates

- `nice -n 19 python3 scripts/check.py` and Python 3.9 via `uv run --python 3.9 --no-project python`: both `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 314 tests in 126.127s, OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 314 tests in 117.321s, OK. Same under `-s scripts`: 5 tests in 0.200s, OK (fixture printed `filed sk-new: Review source`).
- `git diff --cached --check` clean before commit. Main checkout `docket check`: valid, errors [], legacy_skipped 28. Only pre-existing untracked `.pi/` remains.

No remaining scoped implementation work. Coordinator to verify and close.