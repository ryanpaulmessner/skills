# sk-xr6.81 — Check only new lines in tracked capture sources

## What changed

Both `closeout.py design-images` and manifest-based `publish` now check only added lines in ordinary tracked files. The scanner uses zero-context Git hunks for the new line numbers and excludes patch headers. Changed `.pi` fixtures, untracked sources, reports (or `pr.md` for self-publish), and the design pack are still checked in full. The shared name-matching rule and question-filing check did not change.

## Evidence

- Red at `7abebd9`: `nice -n 19 python3 -m unittest -k ignores_base_mention test_closeout` from `skills/dispatch/scripts`. Both tests expected a successful publish after editing only the title in a tracked file. Both got exit 2 with `guide.txt:1`, which was an unchanged base line.
- Green: from the same directory, `nice -n 19 python3 -m unittest -k picture_publish test_closeout` (4 passed), `nice -n 19 python3 -m unittest -k design_images test_closeout` (6 passed), and `nice -n 19 python3 -m unittest test_file_design_question` (5 passed). Both new tests successfully published with the base mention left untouched, then refused a new mention at `guide.txt:4` and left the scratch remote refs unchanged. The fixtures exercise a content line starting with `++` and a line with no final newline.
- `docket check` returned `valid: true` with existing ticket warnings. No live forge or question was used.

## Review findings

- **Standards:** Ready. One shared scanner; per-file literal Git pathspecs avoid parsing quoted patch filenames. `git diff --check 6dc28d37a1827b9ff99b829056d803cbd66db29d...HEAD` was clean.
- **Spec:** Ready. Fixed the Important false refusal from round 1. Ordinary tracked files use added lines on the appropriate base; capture fixtures and reports keep full-file checks. No open findings.
- **Risk:** Ready. Proof level 4: the real scratch-remote tests confirm that grandfathering existing text does not bypass the new-line guard, and compare remote refs before and after refusal. Screenshots are not OCR’d; visual review remains necessary. The coordinator owns the real-name diff grep and publication. No browser or product preview applies.

## Commit and final gates

Passing HEAD: `3acfe68ccc52f4956a304b01e9ad5512f904dd28`. The worktree is clean. Herdr terminal `t6ww` ran `closeout.py gate sk-xr6.81` from the main checkout and exited 0; no interactive test sessions were started. `builds/sk-xr6.81/gates.json` records exit 0 for all seven commands at this HEAD, in order:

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

Remaining: coordinator review, real-name diff grep, and publication.
