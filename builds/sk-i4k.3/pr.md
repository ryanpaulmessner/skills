## Summary

This is SkillOpt Phase 0a, part 1. It adds 12 seeded code-review fixtures, gold labels frozen by SHA-256, and a scorer, with no model and no install.

```text
evals/code-review/
├── scorer.py          # score(review, labels) -> soft, hard, precision, recall, format_failure, near_misses; split_mean
├── build_fixtures.py  # builds each fixture as a tiny git repo with fixed SHAs; --freeze rewrites the manifest
├── fixtures/          # 12 fixture specs: train / selection / test x (Standards, Spec, Risk, clean control)
├── gold/              # gold labels (axis, rule, file, lines); clean controls are []
├── manifest.json      # SHA-256 of each fixture source and gold file, plus base and head SHAs
└── README.md          # output contract, layout, commands
```

**How a review is matched:**
- Axis, rule and file must be equal, and the lines must be within ±5.
- Matching is one-to-one, so a gold label matches at most once.
- A missing or unparsable `findings` block is a format failure and scores 0.

Bug families are unique to each fixture, never shared across splits. Gold labels never enter a fixture repo.

Tickets: sk-i4k.3

## Evidence

The spec's Phase 0a checks this ticket covers all pass in tests, with no model:
- **Check 1:**
  - every gold answer scores soft 1, and an empty answer scores 0
  - a clean control scores 1 with no findings, and 0 with any
- **Check 3:** every fixture's `base...head` diff is non-empty, and no gold text appears in any file the target sees.
- **Check 4:** every file in `skills/code-review/references/` is present in each fixture, byte-identical.

**Tests and gates:**
- `python3 -m unittest discover -s evals/code-review`: 36 tests OK, also on Python 3.9.
- `python3 scripts/check.py`: 0 errors. Dispatch suite: 677 tests OK under the current Python and 3.9.

**Not in this PR:**
- The hook proof, the runner and the fake `codex` binary are sk-i4k.4. The SkillOpt audit is sk-i4k.5.
- Near-miss adjudication is your step before the seed run.
- If `skills/code-review/references/` changes, the manifest has to be re-frozen first.
- The spec's decision 2 says "4 splits of 4" but names three splits, and 12 fixtures make three splits of four. That's a wording slip, fixed in a follow-up.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

It adds test data and a scorer under `evals/`. No skill or dispatch code changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
