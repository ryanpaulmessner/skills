# sk-f19 report

## Changed

Added `skills/walkthrough/` with the skill guide, Node CLI, Playwright driver, declared player state machine and six tests. Added its own-skill entry to `catalog.toml`. Shortened `skills/foreman/SKILL.md`'s description to keep the existing always-on budget; its workflow is unchanged.

The CLI supports check, visible play and headless record. Back revisits narration; Next runs actions and checks presence. Failed steps offer Retry. Record saves a WebM even on a step failure, prints its path and exits nonzero with the step number, `say` and selector. Seed commands are never executed automatically.

Used existing npm-cached Playwright 1.65.0 and installed Chromium. No installs, config changes, commits or ticket mutations. The pre-existing untracked `.pi/` was untouched. `README.md` is absent in this worktree.

## Verified

All evidence paths below are relative to `builds/sk-f19/evidence/` in the main checkout.

- `final-tests.txt`: `WALKTHROUGH_BROWSER_TEST=1 node --test skills/walkthrough/scripts/test_*.cjs`, six passed, zero skipped, exit 0.
- `red-shape.txt`, `red-actions.txt`, `red-record.txt`: failing-first evidence for required seams, including record returning 0 when 1 was expected.
- `check-cli.txt`: the three-step file validates, exit 0. `doc-example.txt` validates the skill's JSON example and script path.
- `play-light.txt` and `play-dark.txt`: actual visible play CLI, all Next actions and Back passed at 1440x900. Opened all four PNGs: `light-intro.png`, `light-changed.png`, `dark-intro.png`, `dark-changed.png`. Narration and highlighted changes are readable in both themes.
- `record-green-final.txt`: exit 0, video at `green-final/page@40d6391935bea72eb39e86740484fbf6.webm`.
- Removed the checked element from the served HTML. `record-missing-final.txt`: exit 1, `Step 1 "Open the editor" failed (check: #editor-ready)`. Failure video is in `missing-final/`.
- Scratch server used `/private/tmp/walkthrough-build/`, port 48931. Stopped its recorded PID and confirmed it no longer exists.

## Review

Sequential self-review against cde86c36765a14d64b942aa1839020f955ad6551, including this uncommitted build. Details in `review.md`.

Standards: fixed the Important finding about ad hoc player state with a pure transition table and effects. No open Critical or Important findings.

Spec: decisions 13–15 and check 6a pass on the static page. The initial review treated the fixed overlay as a minor limitation; review round 1 correctly raised it to Important. Resolved below. Actual live interaction with Ryan was not attempted; it requires his request. The skill documents that mode. Authenticated app behavior is not covered by the static fixture.

## Final gate

`python3 scripts/check.py` initially failed because `/usr/bin/python3` lacks tomllib. Used existing `/opt/homebrew/bin/python3` instead. The first compatible run exposed the description budget overrun; shortened descriptions and reran:

```text
67 skills, always-on ~2499/2500 tokens, 0 errors
exit=0
```

`git diff --check` also exits 0. No new tickets requested. The skill is a command/file-format reference with an executable example; no behavioral agent-repetition study was performed.

## Round 1

Fixed the Important overlay finding. Collapse now replaces the panel with a small `Step N of M` button that expands on click. Move left / Move right switches edges. The declared presentation transitions preserve both choices across steps, Back/Next, retries and full page navigation, including changes made while a step runs. Updated SKILL.md with these controls.

Added a failing-first state regression test, with RED output in `evidence/round1-red.txt`. Added a real CLI browser test for collapse/expand, both edges and persistence through goto and Back/Next. It also clicks an app button in the area the expanded right panel would cover. This prevents repeating the original mistake of checking narration readability without checking access to underlying controls. No lesson ticket was created, per the build's no-ticket-write rule.

Ran the actual visible player on the static page in both themes. Saved and opened all four 1440x900 screenshots:

- `evidence/round1-light-collapsed.png`
- `evidence/round1-light-left.png`
- `evidence/round1-dark-collapsed.png`
- `evidence/round1-dark-left.png`

Both `round1-play-light.txt` and `round1-play-dark.txt` report PASS and exit 0. The collapsed tab is readable, and moving left exposes the top-right app control. Stopped the scratch server by its recorded PID.

Final verification:

- `WALKTHROUGH_BROWSER_TEST=1 node --test skills/walkthrough/scripts/test_*.cjs`: 8 passed, 0 failed, 0 skipped; `evidence/round1-tests.txt`.
- `/opt/homebrew/bin/python3 scripts/check.py`: 67 skills, always-on ~2499/2500 tokens, 0 errors; `evidence/round1-gate.txt`.
- `git diff --check`: exit 0; `evidence/round1-diff-check.txt`.

Standards recheck: presentation state uses pure declared transitions; no open findings. Spec recheck: all requested round 1 controls, persistence checks and screenshots are present. The Important finding is fixed. Live interaction with Ryan remains untested because it requires his request.
