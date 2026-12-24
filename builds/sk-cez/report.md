# sk-cez build report

## Changed

- Dispatch writes `~/…` for home-directory paths in new briefs, loop records, round evidence, and `Reviewed:` stamps. `loop_record.py update` also shortens known path fields in legacy records. Paths outside HOME and free-text notes are unchanged.
- Dispatch expands saved paths before use. The builder and closeout instructions now use the same convention. The checker and both scrubs are unchanged.

## Evidence

- Reproduced the leak in a fake-HOME launch: the generated Worktree field was absolute. The regression test now prepares and starts a build, checks its tracked records, runs the real `scripts/check.py` in the scratch checkout, and executes the generated checkout command with a space in the path.
- Saw `loop_record.py update` retain an absolute report path, instruction targeting reject a `~/work` loop, and closeout write an absolute review stamp before their fixes. The focused rerun passed all 12 cases. The added outside-HOME check passed with the scratch launch check (2 tests).
- Pi expanded `~/` on a temporary `write` probe; the probe file was removed. No interactive test agents were launched. Command terminals: `t35t` (superseded focused run, stopped), `t35v` (first gate run, exited), `t36c` (final gate run, exited).
- Main-checkout `docket check` returned `valid: true` with existing warnings. Its `scripts/check.py` still reports four pre-existing dirty sibling loops (`sk-a8h`, `sk-lnd`, `sk-vk9`, `sk-zss.1`); I left them untouched. The branch gate and scratch launch gate passed.

## Review findings

- **Standards:** Ready. Scoped formatting to path fields; kept ordinary recovery updates append-only unless a legacy path needs rewriting. No lifecycle change.
- **Spec:** Ready. Launch, round, resume, recovery, publish, retire and go-state are covered by fake-HOME tests. Old absolute records still work. The first full run found one stale test expectation for an explicit worktree; replaced it with coverage for preserving an absolute path outside HOME.
- **Risk:** Ready. The safety fact is that shortening does not change the path consumed by a reader: the CLI tests exercise both absolute and `~/` records through the same path checks. The generated shell command expands HOME even when the checkout contains spaces. Arbitrary paths pasted into free-text fills or recovery notes are intentionally not rewritten.

## Final gates

All four commands recorded in order with exit 0 in `builds/sk-cez/gates.json` at HEAD `f0d25a239ee75aa9578798158b5c2611ce06437a`:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Closeout output: `check_gate sk-cez: ok`, `gates fix/sk-cez-home-paths: ok`. Worktree clean. Commits: `9baa01b623b4ea32c6c52d70e2c417ccbb66649e`, `f0d25a239ee75aa9578798158b5c2611ce06437a`. No remaining build work; publication and the unrelated sibling records are with the coordinator.
