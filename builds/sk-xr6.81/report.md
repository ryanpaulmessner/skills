# sk-xr6.81 — Owner names in public captures

## What changed

- `closeout.py design-images <ticket> --png TICKET/NAME/FILE.png` replaces the manual design-round push. Only the recorded coordinator can run it from the main checkout. It checks the prototype sources, design pack if present, and draft report before pushing only the listed PNGs. It prints full-SHA `Image:` lines after verifying the remote blobs.
- Manifest-based `closeout.py publish` uses the same name check before pushing evidence. `file-design-question.py` also checks the final report before filing the question. `DISPATCH_OWNER_NAMES` is a local comma-separated environment setting; missing configuration refuses with a setup hint. A match reports the file and line without echoing the matched text.
- Builders now draft the report at the recorded `Report:` path **before** sending `[<ticket> images]`. They append the returned pinned `Image:` lines before sending the final report. The workflow is documented in `skills/dispatch/closeout.md` and `skills/dispatch/launch.md`.

## Evidence

- Red: a real Git scratch remote acquired `pr-assets` when the old manual design-round path published a fixture containing `Raised by Alex in owner chat`. The scripted manifest publish also returned `0` where the regression test expected refusal (`2`); question filing returned `0` rather than refusing a named final report. A separate red test showed that the manifest path initially missed an ignored `.pi` fixture.
- Green from `skills/dispatch/scripts`: `nice -n 19 python3 -m unittest -k 'picture_publish' test_closeout` (3 passed), `nice -n 19 python3 -m unittest -k 'design_images' test_closeout` (5 passed), and `nice -n 19 python3 -m unittest test_file_design_question` (5 passed). The refusal cases named the fixture/report and line and left the scratch remote without a `pr-assets` ref. The successful case accepted a different name, a longer word containing the configured name, and a binary fixture; the remote tree held the one reviewed PNG and no prototype branch.
- `docket check` in the main checkout returned `valid: true`, with pre-existing ticket warnings. No real remote or question was used for testing.

## Review findings

- **Standards — Ready.** Reused the existing worktree checks, closeout plan executor and picture plumbing. The two command paths share one scanner and one push/verification function. Reviewed against `6dc28d37a1827b9ff99b829056d803cbd66db29d`; `git diff --check` passed. No open findings.
- **Spec — Ready.** Fixed the missing check on ignored `.pi` sources in manifest publish, with a red/green test. Reviewed both publication paths and confirmed question filing is downstream of image publication, so its check rescans the final report. No open findings. The coordinator owns the real-name diff grep.
- **Risk — Ready.** Proof level 4: real temporary Git remotes show a refusal leaves no ref, while success publishes the exact listed blob and uses its full SHA. Image content is not OCR’d; coordinator visual review and recapture still matter. The local setting must be available to both publication and question filing. A pre-pin draft may appear under the legacy board’s `unreported` view while the builder is idle; the docs distinguish a draft from a report with pinned images. No board changes or live forge verification.

## Commits and final gates

- `93a4c7255311242e26fb03fe9e18f3743568229a` — check owner names before publishing captures
- `7abebd9c7baf7516fc3c703e848a6fdfc9fb3712` — check local capture fixtures on both publish paths

`closeout.py gate sk-xr6.81` ran in Herdr terminal `t6vf` from the main checkout and exited 0. No interactive test sessions were started. The worktree is clean; the passing HEAD is `7abebd9c7baf7516fc3c703e848a6fdfc9fb3712`. `builds/sk-xr6.81/gates.json` records exit 0 for these exact commands, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.81: ok
gates fix/sk-xr6.81-owner-name: ok
```

Remaining: coordinator review, real-name diff grep, and publication. No browser or product preview applies.
