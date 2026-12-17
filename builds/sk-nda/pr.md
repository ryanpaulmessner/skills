## Summary

README review at the close of the sk-nda epic (the skills speak docket and Herdr, not foreman).

```diff
 README.md, "Find a build"
+ `coordinator-start <repo>` starts a repo's coordinator, or brings back the session of one whose
+ terminal was closed (`--fresh` starts a new one); docket's window uses the same command.
```

The rest of the README was read against the epic's twenty-two tickets and already matches: the build commands (`launch.py`, `closeout.py`, `sync-main.py`), approval on docket's Pull requests screen, and records reaching `main` in their own pull request were added during the epic. It does not mention foreman.

## Evidence

- `python3 scripts/check.py` was rerun by `closeout.py publish` on the merged branch.
- `coordinator-start --help` lists `--fresh` and `--focus`; a real resume (GW2) and a real focus of the global coordinator were confirmed by the owner on 2026-12-14.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

🤖 Generated with [Claude Code](https://claude.com/claude-code)
