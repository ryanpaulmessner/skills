## Summary

`launch.py go` and `prepare` now refuse a build name Herdr would refuse, before they touch anything. On 2026-12-21 a 33-character name (`sk-xr6.54-approved-attempt-marker`) passed prepare and failed only at start, after the worktree, branch, loop record and brief existed; the coordinator had to rename it by hand in both files.

```diff
 launch.py go | prepare --name <name>
+  longer than 32 characters        -> "Herdr build names are limited to 32 characters (got 33)"
+  characters outside a-z 0-9 . _ - -> "Herdr cannot use build name …"
+  both refused before any slot ask, worktree, branch or loop record
```

- The `<ticket id>-<slug>` rule is unchanged; the limit applies to the full name. `SKILL.md`, `launch.md` and `--help` say so.
- No rename command for records that already carry a bad name: renaming safely means changing `loop.md` and the live brief together and handling a launch already marked attempted. That stays a coordinator recovery.

## Evidence

Try it: `python3 skills/dispatch/scripts/launch.py prepare sk-xr6.63 --name sk-xr6.63-a-name-that-is-far-too-long --branch fix/x` from the main checkout. Expected: exit 2 with the 32-character message, and no new worktree or branch.

- Live `hc run` refused the 33-character name and accepted its 32-character version; it also refused an empty name, uppercase and a leading dot.
- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_prepare_refuses_build_name_over_32_characters_without_preparing` failed `0 != 2` and prepared a worktree.

  **After:** seven focused tests pass: 32 accepted, 33 refused by `prepare` and both `go` modes with no side effects, a bad ticket-prefix character, and the name still reaching `hc run` and `herdr.space` unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

A name that worked before still works; only names Herdr would refuse at start are now refused earlier.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
