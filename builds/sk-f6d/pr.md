## Summary

Skills' test suite now runs its modules in parallel, which more than halves the time builds spend in test gates.

```text
run_tests.py -s FOLDER [-j JOBS] [--timeout SECONDS]
  each test*.py -> own `python -m unittest <module>` process, largest first
  jobs: a quarter of the cores (4 on this machine)
  a module still running at --timeout (default 1800 s) has its process group killed and fails by name
  prints the total `Ran N tests`, full output of any failing module, exits 1 on failure
```

```diff
 .factory/imports/house.yaml   (skills' build gates)
-  python3 -m unittest discover -s skills/dispatch/scripts and -s scripts
+  nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts and -s scripts,
+  then the same under uv run --python 3.9 --no-project python
 AGENTS.md (Rules: how the 3.9 minimum is checked) names run_tests.py
```

No test was removed, skipped or weakened. Both Python versions still run on every build.

Tickets: sk-f6d

## Evidence

**Before:** median 889.7 s (14.8 min) for the four gates on one commit, over three runs.
**After:** median 402.8 s (6.7 min), with runs alternating at load averages of 4 to 8 on 16 cores.

At the final head, the system suite takes 214 s and the 3.9 suite 203 s.

| Gate | Before | After |
| --- | --- | --- |
| system suite | 478 s serial | 207 s |
| 3.9 suite | 413 s serial | 202 s |

The slow tests are subprocess-heavy (`test_closeout` 226 s, `test_launch` 182 s serial), so module-level parallelism needs no test changes. Each module sets its own temporary `HOME`, and none binds a port.

`test_run_tests.py` covers:
- counts, failure propagation, import errors, the jobs default and module order
- a hung module that starts a grandchild: the run ends within 30 s, names the module and kills the group

Gates at the final head:
- `verify-factory-stage-log/check.py`, `scripts/check.py` and `repo_factory.py --require` pass
- both suites pass on both Pythons

**Not measured:**
- the speed-up when 8 builds run gates at once
- dropping `nice`, which is kept

## Merge Danger

**Door:** two-way

**Blast Radius:** skills gates

Skills builds' gate commands change through the repo factory file. Other repos' briefs are untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
