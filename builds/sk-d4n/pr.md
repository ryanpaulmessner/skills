## Summary

A Pi build can no longer delete or move a folder that contains docket's owner records: `<data>/docket/records`, the legacy `<data>/docket/approvals`, or any folder above them, such as `<data>/docket`, `<data>`, `~` or `/`.

```diff
 check-file.py shell walk
   for each operand
     protect(path)                        # writes into a store (sk-em2)
+    if the command deletes this operand  # rm, rmdir, unlink, shred, trash, trash-put,
+                                         # mv's sources, find … -delete start paths
+      and the path holds a store         # the store is inside it
+        refuse (OWNER_REFUSAL)
```

Commands that only name those folders still pass, for example `ls`, `cd`, `cat`, `find` without `-delete`, and writing or removing `<data>/docket/requests.json`. A bare `~` is now expanded like `~/…`.

The coordinator added `trash` and `trash-put`, since `rm` is aliased to `trash` on this machine.

Tickets: sk-d4n

## Evidence

- **Before:** `node pi/house-guard/test.ts` on main: 384 ok. The new block cases (`rm -rf <data>/docket`, `rm -r <data>`, `rmdir`, `mv <data>/docket /tmp/x`, `find <data>/docket -delete`) let the command through.
  **After:** 406 ok, `all ok`. That includes the refusals, the legacy approvals ancestor, `trash`, the allow list and the case with `$XDG_DATA_HOME` set.
- `python3 scripts/check.py`: 0 errors. Both dispatch unittest runs (current and 3.9): 677 tests, OK.

Not covered:
- an unset variable in a path (`rm -rf "$XDG_DATA_HOME/docket"` with it unset)
- deletes run in a child process (`find -exec rm`, `xargs rm`)
- the legacy `.git/docket`, which docket-sh3.7 retires

Whether Claude's hook (dotfiles) covers these deletes is with the dotfiles coordinator.

## Merge Danger

**Door:** two-way

**Blast Radius:** pi-guard

Pi builds in every repo are refused deletes and moves of folders that hold docket records. Dotfiles now runs `test.ts` on hook changes (dot-sj8), so this has to stay green.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
