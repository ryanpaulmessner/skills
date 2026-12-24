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

**Blast Radius:** records

Unfiltered `records` now includes drafts and assets under `docs/specs/`. Preview with `records --list` before publishing. Automatic carriage by `publish` is limited to named specs and their matching design files.

## Review notes

Reviewed `1d7e40d..acff82d591d9436b7db158d1e2d8c14abc885bc7` in this session.

- **Standards:** No findings. Reuses the documents step, safe paths, rollback and scrubber. No new dependency or lifecycle.
- **Spec:** No findings. Both the child and ancestor reference cases passed. Scratch `docket check --all` accepted both spec paths. Main checkout `--all` separately flagged four unrelated existing paths: the Beads skill, third-party notices and two sk-devserve-mac documents.
- **Risk:** No findings. Sync needs to recognize local spec copies or they block fast-forward. The CLI round trip passed; a direct `managed` probe accepted nested spec assets and rejected `docs/other.md` and `docs/specs-old/demo.md`.
- Not verified: live forge and Python 3.9, reserved for publication. Commit hook passed with unrelated no-Go and idle-claim warnings for sk-mdw, sk-rsv and sk-ser. No test terminals started.
