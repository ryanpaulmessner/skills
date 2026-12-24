## Summary

`launch.py worker --scratch` marks the helper terminal it starts with `scratch=1`, so orient and the watcher don't count it as a build. On 2026-12-20 a foreman build (fm-0v5.7) needed a throwaway helper and had to write its own hc wrapper to get that label.

```diff
 launch.py worker NAME TICKET [--round N] [--packet FILE]
+                             [--scratch]      adds --label scratch=1 to hc run
 hc-contract.py
-  run --bg --json --parent --cwd --label --
+  run ... --label x3 --        worker
+  run ... --label x4 --        worker --scratch   (probed; a fifth label fails the scan)
```

- Without `--scratch`, `hc run` gets the same arguments and the receipt is unchanged.
- Build terminals and their ticket labels are untouched.

## Evidence

Nothing to try by hand without a factory build that starts workers.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_scratch_worker_adds_the_scratch_label` failed with `('--label', 'scratch=1') not found`.

  **After:** it passes, and so does `test_worker_launches_reviewer_as_caller_child`, which pins the unchanged call without the flag.

- `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_hc*.py'`: 18 tests pass, including a scan that rejects an unprobed label count and the contract probe against a fake hc.

Not verified against live Herdr.

## Merge Danger

**Door:** two-way

**Blast Radius:** callers of `launch.py worker`

Opt-in flag; existing calls are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
