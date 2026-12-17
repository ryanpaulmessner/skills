## Summary

`pi/house-guard/test.ts` now proves that pi enforces the push hook's ticket-id branch rule. Four cases go through the real hook entry point in the existing fixture repo, which gets a `docket.toml` with prefix `demo`:

```text
block  git push origin feat/search:feat/search                      # no ticket id
block  git push origin feat/other-123-search:feat/other-123-search  # another repo's prefix
allow  git push origin feat/demo-123-search:feat/demo-123-search    # own id
allow  git push origin pr-assets:pr-assets
```

Both refusals must carry the hook's ticket message, not just any block. No hook or guard code changed.

## Evidence

- **Before:** no case mentioned the branch rule (`rg -c 'branch-ticket|pr-assets' pi/house-guard/test.ts` printed nothing).
  **After:** `node pi/house-guard/test.ts` prints the four `ok` lines and `all ok`; the build ran it twice and the coordinator once on the branch.
- Vacuity check: with each new expectation inverted in turn, the run exits 1 with `1 FAILED` for that case, so none passes by accident.
- `python3 scripts/check.py`: 0 errors.

**Not verified:** no real push to a remote is made, by design; the hook is exercised on the command text.

## Merge Danger

**Door:** two-way

**Blast Radius:** tests

🤖 Generated with [Claude Code](https://claude.com/claude-code)
