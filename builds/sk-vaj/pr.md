## Summary

The house-guard test's merge examples use `--merge`, so the test keeps passing once dotfiles' merge guard refuses squash and rebase merges (dot-qot, docket merge-strategy decision 22).

```diff
 pi/house-guard/test.ts
-  merge = gh pr merge 42 --squash <pin>           allowed spellings: --squash, -sd
+  merge = gh pr merge 42 --merge <pin>            allowed spellings: --merge, -md
-  block cases for other reasons use --squash
+  block cases for other reasons use --merge, so their own reason stays the first refusal
```

Tickets: sk-vaj

## Evidence

- `node pi/house-guard/test.ts` against today's dotfiles hooks: 441 ok.
- The same test against dot-qot's branch (`HOUSE_GUARD_HOOKS_DIR` pointed at it): 441 ok. Before, dot-qot's build found 33 failing lines.
- `grep -- "--squash\|-sd\b\|--rebase" pi/house-guard/test.ts`: no matches.
- No refusal case for a pinned squash was added, because today's hook allows one. Dot-qot adds the refusal and can test it there.

No Try it: tests only.

## Merge Danger

**Door:** two-way

**Blast Radius:** tests only

🤖 Generated with [Claude Code](https://claude.com/claude-code)
