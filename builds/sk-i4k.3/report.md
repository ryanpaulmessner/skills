# sk-i4k.3 report: SkillOpt Phase 0a fixtures, gold labels and scorer

Status: complete for the brief's Done-when. Not user-facing: no Try it block, no preview, no design round.

## Summary

- `evals/code-review/scorer.py`: pure scorer. `score(review_text, labels)` returns `soft`, `hard`, `precision`, `recall`, `tp`, `fp`, `fn`, `format_failure` and `near_misses`. `split_mean(scores)` is the mean of `soft`. Matching is ±5 lines on equal axis, rule and file, with maximum one-to-one assignment, so a gold label matches at most once. A missing or unparsable `findings` block is a format failure and scores 0.
- `evals/code-review/fixtures/`: 12 fixture specs in three splits (`train`, `selection`, `test`) of four. Each split has one Standards, one Spec, one Risk seeded fixture and one clean control. Bug families are unique per fixture and never shared across splits.
- `evals/code-review/build_fixtures.py`: builds each fixture as a git repo in a directory you name. Commit metadata is fixed, so SHAs are stable. Copies `common/` and the skill's `references/` into each repo. Gold labels are never copied in.
- `evals/code-review/gold/`: 12 gold files. Clean controls are `[]`.
- `evals/code-review/manifest.json`: frozen SHA-256 of each fixture's source and gold file, plus base and head SHAs. `build_fixtures.py --freeze` rewrites it.
- `evals/code-review/README.md`: output contract, layout, commands.
- Test suites: `test_scorer.py` (25 tests) and `test_fixtures.py` (11 tests: manifest, diff non-empty, no gold text in target-visible files, references present, gold locations valid, gold scores 1, split shape, disjoint families, no owner identifiers).

## Evidence

Commits on `feat/sk-i4k.3-fixtures-scorer`:
- `eb5836e` feat(sk-i4k.3): code-review scorer with matching, format failures and split means
- `2556a3a` feat(sk-i4k.3): twelve seeded code-review fixtures, frozen gold labels and manifest (HEAD)

The brief's diff base is `6ca64ed`. The closeout record names `1c7ec72` as its base; I did not reconcile that. Nothing was pushed.

Gates, recorded with `closeout.py gate sk-i4k.3` at HEAD `2556a3a`. The record is `builds/sk-i4k.3/gates.json`:
1. `python3 -m unittest discover -s evals/code-review`: exit 0, 36 tests
2. `python3 scripts/check.py`: exit 0, "68 skills, always-on ~2469/2500 tokens, 0 errors"
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: exit 0, 677 tests
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: exit 0, 677 tests

The evals tests also pass on Python 3.9 (`uv run --python 3.9`): 36 tests, OK.

Spec checks in this ticket's scope:
- Check 1: gold answers score 1, empty answers score 0, clean control scores 1 with no findings and 0 with any. Tested in `test_scorer.py` and `test_fixtures.py`, no model.
- Check 3: every fixture's `base...head` diff is non-empty and base and head resolve. No gold note text appears in any target-visible file.
- Check 4: every file in `skills/code-review/references/` is present in each fixture, byte-identical.

## Review notes

Self-review on `6ca64ed..2556a3a`, axes run in this session without subagents.

**Standards**: no Critical or Important findings. Open Minor items:
- The clean-control branch of `score` reports `precision` 0.0 and `recall` 1.0 when findings exist. The convention is not in the docstring yet. Harmless for the gate, but it should be written down.
- `test_scorer.py` and `test_fixtures.py` reach into `scorer._span`. Fine for tests, but it is private.

**Spec**: no open findings against the ticket. Every item in its "How to check" list has a test. Scope held to `evals/code-review/`. No `skills/`, `catalog.toml`, `factory/`, `pi/`, `research/` or `docs/specs/` changes.

**Risk**: not triggered. The diff adds no production code path, persistence, wire format, public API, shared config or concurrency. `manifest.json` is read only by the tests. The fixtures themselves model Risk findings; their gold is checked by the tests.

Fix made during the build: the first commit attempt of the fixtures was rejected by the docket check, which treats `SPEC.md` and `REQUEST.md` inside fixtures as misplaced document paths. I renamed them to `spec.txt` and `request.txt`, re-froze the manifest before any seed run, and committed again. The commit that landed is `2556a3a`.

## Discovered work (not filed here; coordinator to file)

1. **Spec wording mismatch.** `docs/specs/skillopt-first-experiment.md` decision 2 says "4 splits of 4", but the same decision lists train, selection and test, and the ticket and fixture count are 12. I built three splits of four. The spec text should be corrected before the seed run, or the owner should confirm three splits.
2. **Docket commit hook and fixture filenames.** Commit-time docket validation rejects `SPEC.md` and `REQUEST.md` in any tree, even fixture data. Worth a lesson ticket: fixtures should not use document-looking names, or the hook should exempt `evals/`.
3. **Spec not on main.** I read the spec from `~/dev/utils/i4k2-skillopt-spec/docs/specs/`, per the brief. It still needs to land on main when the sk-i4k.2 PR merges.

## Remaining work (not in this ticket's Done-when)

- Spec check 2 (hook proof, no model), check 5 (SkillOpt source audit at the pin) and check 6 (runner refusal and fake-codex tests). These belong to later tickets, not sk-i4k.3.
- Spec decision 5's wrapper prompt and output contract are for the runner (sk-i4k.4). The scorer already parses the `findings` block.
- Near-miss adjudication is the owner's step before the seed run. The scorer reports `near_misses` but does not adjudicate.
- `manifest.json` freezes SHAs and hashes. If `skills/code-review/references/` changes, the base SHAs change and the manifest must be re-frozen with `--freeze`. Do that before any seed run.

## Final gate output

```
closeout.py gate sk-i4k.3  (tip 2556a3aed09feadbe4f6b3efb92231b7a15a51a5, base 1c7ec7221cec90491481da71182218e929293ec1)
  python3 -m unittest discover -s evals/code-review                                   exit 0
  python3 scripts/check.py                                                            exit 0
  nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts                  exit 0
  uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts   exit 0
check_gate sk-i4k.3: ok
```

No child sessions or terminals were started. None need `hc kill`. No ticket status changed.
