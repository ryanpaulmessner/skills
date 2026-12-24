## Summary

The first child can publish without a separate records PR.

```text
publish child → add missing ancestors → add missing named specs and design packs
records --folder docs → only changes under docs/specs/
```

## Evidence

- **Before:** The scratch repo’s pre-commit hook stopped `publish x-1` at `documents`: `missing parent: x-2`. `records --list --folder docs` rejected `docs`.
- **After:** The same publish passed real `docket check --all` with the parent, child, spec and design pack. A work-branch test carried a parent and grandparent once, skipped an unnamed draft and preserved the target copies on the second sibling’s publish. Records listed and committed only the spec; sync dropped the local copy after home-prefix scrubbing.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 406 tests in 228.411s, OK. Main checkout `docket check`: valid, 28 legacy paths skipped. `git diff --check`: clean.
- No UI to try. Tests used local Git remotes and a fake forge, not a real pull request.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

Unfiltered `records` now includes drafts and assets under `docs/specs/`. Preview with `records --list` before publishing. Automatic carriage by `publish` is limited to named specs and their matching design files.

Every coordinator's publish and sync now also look at `docs/specs/`. In a repo with unpublished drafts there, `records` without `--folder` now takes them too; `sync-main.py` treats them as records.

Reported by the docket coordinator on 2026-12-17: the first child of docket-8i6 failed to publish for its missing epic, worked around with a records pull request.

**Not verified:** a real publish of a first child under a new epic; the next one in docket is the first.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
