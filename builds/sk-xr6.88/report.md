# sk-xr6.88 — Live-build design images

## Changed

`closeout.py design-images` now lets the recorded coordinator publish reviewed PNGs for a live build before the owner picks an option. Each pictured ticket must already carry the Docket `design` label. This follows the coordinator’s correction to the brief: requiring a recorded pick would prevent getting the pinned URLs needed to file the first question. Live-build images come from the checked commit, not the index or working tree. Mockups-only rounds still use the existing working-tree path. The coordinator, worktree, recorded-base ancestry, owner-name and PNG-path checks remain in place. `skills/dispatch/closeout.md` documents when to use the command.

Commit: `a2fcbd57ebf73344ad70caae85bba36f96f13f0a` on `fix/sk-xr6.88-live-design-images`; base `266636464f23f8ffa0b63c234d92f09308ee1f70`. Worktree clean. No push or PR.

## Evidence

- RED: `cd skills/dispatch/scripts && TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_closeout -k test_design_images_publishes_committed_pngs_before_live_pick` failed with exit 2 at `check_design_images`: the earlier recorded-pick gate refused the labelled build before the question existed. The original post-pick reproducer also failed against the brief’s base with `design-images needs a mockups-only design round` before the coordinator corrected the gate.
- GREEN: `cd skills/dispatch/scripts && TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_closeout -k design_images` — 9 passed. The fake remote contains only the reviewed PNG, its blob matches committed HEAD despite a different working-tree PNG, and the build branch stays unpublished. Unlabelled and staged-only cases refuse without creating `pr-assets`.
- `git diff 266636464f23f8ffa0b63c234d92f09308ee1f70...HEAD --check` passed. `docket check` in the main checkout returned `valid: true`, no errors; existing unrelated ticket warnings remain.

## Review

- **Standards — Ready.** The diff stays at the design-images seam, uses standard-library Python, and adds no stage transition or record format. Tests use the CLI fixture. No open findings. Declined: unrelated dispatch style.
- **Spec — Ready.** Fixed the initial ordering blocker using the coordinator’s revised criterion: publication is possible before a question or pick; the refusal tells an unlabelled ticket what to add. Existing mockup and safety checks still run. No open findings. Declined: changes to question filing or owner-pick recording.
- **Risk — Ready.** The pinned live-build object is the regular PNG blob found at the same commit used for the recorded-base check. The CLI tests prove this against a fake remote (level 4), including rejection of a staged-only image. The publish target remains `pr-assets`; neither the build branch nor product files were published. The existing owner-name scan still checks source and report text, not text rendered inside PNGs. Declined: live GitHub publication and browser checks; neither was part of this build.

## Final gates

Herdr terminal `t7g7` (exited 0) ran `closeout.py gate sk-xr6.88` from the main checkout under `TMPDIR=/var/tmp nice -n 19`, with these `--gate` arguments in order:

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

`builds/sk-xr6.88/gates.json` records all eight exit codes as 0 for `a2fcbd57ebf73344ad70caae85bba36f96f13f0a`. No test-agent terminals or preview. Remaining: coordinator publication only.
