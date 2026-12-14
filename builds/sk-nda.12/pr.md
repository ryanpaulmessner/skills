## Summary

pi's file-edit check now asks the guard one question: may a file tool write this destination? The edit text is no longer handed to the guard, so prose can't be mistaken for a command. This is the skills half of dotfiles pull request 58 (dot-qgq), which added `file_write(path, cwd)` to `docket-owner.py`.

```diff
 pi edit / write  ->  pi/house-guard/check-file.py  ->  ~/.claude/hooks/docket-owner.py
-    writes(["printf", "builds <edit text> .", ">", <path>], cwd)   # text parsed as shell tokens
+    file_write(<path>, cwd)                                         # destination only
   refused -> "ask the owner through a docket question"; a missing or failing hook still refuses
```

## Try it

Nothing to run by hand. After merge the parked sk-nda.10 build applies its patch to `skills/tickets/SKILL.md` with a normal pi edit, which is the edit that was refused.

## Evidence

- **Before:** a pi build's edit to `skills/tickets/SKILL.md` was refused: `tickets/` in the path plus the word "go" in the text read as a go-mark write. New cases in `pi/house-guard/test.ts` failed: both prose texts to that file were blocked. Two existing cases were also failing on main since dotfiles 58 went live (`questions/linked.md`, a symlink in a records folder, was allowed).
  **After:** `node pi/house-guard/test.ts` exits 0 with 217 cases: both prose texts allowed for edit and write; `steps/s.json`, `questions/`, the go store, the build limit, the config file, aliases and symlinks still refused; a missing hook still refuses.
- `python3 pi/house-guard/live.py` (a real pi session in a scratch repo): the write to the go store is refused, the write to `notes.md` succeeds.

**Changed on purpose:** a file-tool edit of a ticket file whose text contains `go: true` was refused and is now allowed. Go marks live in the go store, which stays protected by path; the dotfiles pull request body says the same. The shell rule for that text is unchanged. The test expectation is updated with a comment.

## Merge Danger

**Door:** two-way

**Blast Radius:** guard

Every pi edit and write passes through this file. If the installed `docket-owner.py` lacked `file_write`, every pi edit would be refused; it is installed (checked before starting).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
