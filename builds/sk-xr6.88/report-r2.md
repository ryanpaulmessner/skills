# sk-xr6.88 — Round 2: Keep mockups out of the build branch

## Changed

`design-images` now reads live-build PNGs from untracked worktree files under `.pi/design/`, using the same PNG reader as mockups-only rounds. It refuses any reviewed live-build PNG in the index or HEAD and says to keep mockups out of the build branch. Each pictured live-build ticket still needs the Docket `design` label; no owner pick is required. Coordinator, worktree, base-ancestry, owner-name and PNG-path checks remain in place. `skills/dispatch/closeout.md` now tells coordinators to leave the PNGs untracked.

Round 2 commit: `b26f6075e2dcd8219c7b6de200afc49c22c021ae`; round 1 commit: `a2fcbd57ebf73344ad70caae85bba36f96f13f0a`. The worktree is clean. Nothing pushed or merged.

## Evidence

- RED at `a2fcbd5`, test change only: `cd skills/dispatch/scripts && TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_closeout -k test_design_images_refuses_tracked_png_for_labelled_live_build` failed as expected: `0 != 2`; the command published the tracked PNG and printed an `Image:` line instead of refusing it.
- GREEN: `cd skills/dispatch/scripts && TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_closeout -k design_images` — 9 passed. The fake remote receives the exact bytes of the reviewed untracked PNG and a pinned URL; no other files or build branch are pushed. The command refuses staged additions, committed PNGs even with a staged removal, and unlabelled live builds. Existing mockups-only tests pass.
- `git diff 266636464f23f8ffa0b63c234d92f09308ee1f70...HEAD --check` passed. Main-checkout `docket check` returned `valid: true`, no errors; existing unrelated warnings remain.

## Review

- **Standards — Ready.** The final diff against the brief base stays in the design-images checks, CLI tests and one doc paragraph. Both build types share the original PNG publication path. No open findings. Declined: unrelated dispatch refactors.
- **Spec — Ready.** Fixed the Important round 2 finding: reviewed images no longer need to enter product history. The tracked-path guard is live-build-only. No open findings. Declined: changes to question filing or owner-pick recording.
- **Risk — Ready.** A match in either the index or HEAD refuses before the `pr-assets` push. The CLI tests prove this against the fake remote (level 4). The guard checks current tracking state, not old commits or later edits to the branch. No open findings within scope. Declined: live GitHub publication and browser checks; neither was part of this build.

## Final gates

Herdr terminal `t7j2` (exited 0) ran `closeout.py gate sk-xr6.88` from the main checkout under `TMPDIR=/var/tmp nice -n 19`, with these `--gate` arguments in order:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
python3 .claude/skills/verify-merge-approval/check.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.88: ok
gates fix/sk-xr6.88-live-design-images: ok
```

`builds/sk-xr6.88/gates.json` records all eight exit codes as 0 for `b26f6075e2dcd8219c7b6de200afc49c22c021ae`. The gate receipt observed the cached tracking base at `758a769be7065fbf3834a63e929ac429a64399a8`; the branch review remained pinned to brief base `266636464f23f8ffa0b63c234d92f09308ee1f70`. No preview or test-agent terminals. Remaining: coordinator publication only.
