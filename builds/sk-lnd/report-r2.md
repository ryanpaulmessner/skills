# sk-lnd round 2 report

## Changed

Merged local `main` (`178f10dbea0a016088b58b4fd1da929d0f98ab14`) into the build branch. The net diff from that parent touches three files:

- `factory/workers/builder/worker.md`: the path-only fallback now lives beside the ordinary retry rule. A refused question uses the fallback instead of retrying the original send. The builder waits for an answer, even if the path-only send is refused.
- `skills/dispatch/scripts/test_launch.py`: the regression reads the actual launch prompt argument, checks that the rule occurs once, and checks that the rendered brief does not duplicate it. The resolved `skills/dispatch/brief-template.md` matches `main` exactly.
- `skills/dispatch/SKILL.md`: retained the coordinator instruction to read the question file from the path it receives.

## Evidence and review

- **Standards:** Ready. The fixed rule lives in the worker body, in two adjacent lines, with no launcher logic or template change relative to `main`.
- **Spec:** Ready. The retargeted test failed before the move (`0 != 1`) and passed afterward. It checks the worktree path, the path-only message, the retry exception, and the instruction to stop on a second refusal.
- **Risk:** Ready. The integration conflict was resolved in favor of the new template layout. Three focused tests passed: `test_launch_prompt_carries_question_file_fallback_once`, `test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules`, and `test_round_from_findings`. No open findings. Live refusals and agent adherence were not exercised; verification covers prompt delivery and rendering. No test terminals were started.

## Final gates

`closeout.py gate sk-lnd` recorded these commands in order in `builds/sk-lnd/gates.json`, all exit 0 at `72b4f3c91db717b11d16a5f84ddf01f291ccd014`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output: `check_gate sk-lnd: ok`; `gates fix/sk-lnd-refused-ask: ok`. The worktree is clean, `git diff --check main...HEAD` passed, and `docket check` returned zero errors with unrelated queue warnings.

## Remaining work

No build work remains. Round 2 commit: `72b4f3c91db717b11d16a5f84ddf01f291ccd014`. Publication stays with the coordinator.
