# sk-77o merge round

## Changed

Merged local main at `6538341aac230397d1986f8af09e4bffe7465e00`. Main's 180-second closeout wait, `DISPATCH_GIT_LOCK_TIMEOUT` override, and checkout phases are unchanged. Dropped the branch's separate 120-second push budget and test-only timeout injection. Both `closeout.py` and `sync-main.py` match the merged main commit.

Dispatch wait notices and timeouts now name the command and PID if the checkout lock holder supplies them. The `.git/dispatch-git-holder` sidecar provides diagnostics only. Missing, stale, or unreadable details leave the original message unchanged. The `.git/objects` flock still decides who can take the lock.

## Evidence and review

- **Standards: Ready.** The changes beyond merged main are confined to `ask.py`, `test_ask.py`, and `test_closeout.py`. The diff passed `git diff --check`. No open findings.
- **Spec: Ready.** Preserved main's independent wait tests and adapted the real-Git publish tests to the narrowed behavior. Six focused closeout tests passed, including the two main wait tests, main's override test, linked-checkout cleanup, and the push regressions. One push test waited two seconds, printed the holder once, and verified the pushed ref on the local bare remote. The other used `DISPATCH_GIT_LOCK_TIMEOUT=0.2`, named the holder in the refusal after gates, and confirmed no remote branch was created. No tests contradicted each other. The earlier cherry-pick `99a20fd` is in history; neither main-test repair differs from merged main.
- **Risk: Ready.** All 17 ask tests passed. Real flock tests prove that missing, stale, or unreadable sidecars do not affect lock admission and preserve the generic wait and timeout. The linked-checkout test confirms both sidecars are removed after use. Other owner-ask locks are unchanged. No open findings.

No remaining build work. Did not test a 180-second expiry or publish to live GitHub. No browser check required. `docket check` in the main checkout returned valid with zero errors and unrelated backlog warnings.

## Final gates

Passing merge commit: `77a2e15e03c6c05fbe0a8ffbe76045ebc33a8484`. Worktree clean. Ran `closeout.py gate sk-77o` once in Herdr terminal `t64f`; it finished with exit 0 and recorded each command in `builds/sk-77o/gates.json` at that commit:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
6. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
7. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

```text
check_gate sk-77o: ok
gates fix/sk-77o-publish-lock: ok
```

No child agents. `t64f` is the only child terminal and has exited.
