## Summary

The code-review eval's tests now pass on Python 3.9. The eval ran the edit hook with a bare `python3`, so under a 3.9 run the hook itself ran on 3.9 and crashed on its `match` statement. Claude Code runs the hook through `hook-python.sh`, which picks a current Python. The eval now runs it the same way.

```diff
 evals/code-review/runner.py (HookProof edit check)
-  python3 -I ~/.claude/hooks/docket-owner.py
+  ~/.claude/hooks/hook-python.sh docket-owner.py     # as Claude Code's settings run it
 evals/code-review/README.md
+  gate: uv run --python 3.9 --no-project python -m unittest discover -s evals/code-review
```

Tickets: sk-uye

## Evidence

- **Before:** on 3.9, three of the 81 tests failed. Both edit checks crashed at `docket-owner.py:526` (`match call:`, `SyntaxError`), because the bare `python3` picked 3.9.25.
- **After:** all 81 tests pass on 3.14.10 and on 3.9.25. A run against the real hook gives 0 for a scratch file and 2 for the protected approvals path.
- Gates at 762552e: `scripts/check.py`, and the eval suite on both Pythons, all pass.

The hook didn't need a change: it's meant to run through its launcher.

## Merge Danger

**Door:** two-way

**Blast Radius:** code-review eval

Test harness only.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
