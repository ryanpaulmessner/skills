# sk-xr6.53: Fix rounds on design mockups

## Changed

`skills/dispatch/scripts/launch.py`: removed the blanket design-round refusal in `prepared()` with coordinator approval. Changed the argument at `start()` rather than relaxing `check_approval()` for all callers. When `start()` continues a round, approval checking accepts `Design round: mockups only` only if that exact line is already the loop's sole Design record. First launches and the `design` command keep their existing rules.

`round` takes the same terminal states as a product fix round. It starts a terminal when the previous one is finished or gone. It sends to a live terminal only when the recorded terminal matches and reports `idle` or `done` with a valid turn. Mid-turn, blocked, error, unreadable, mismatched, or competing live terminals still refuse. Pickup, slot, hold, and worktree checks still apply. A product build still cannot record or run on the mockups-only line.

## Evidence

CLI red: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_round_starts_after_a_finished_design_round` exited 1. `round --from` returned 2 with `launch: design round; inspect …`. With only that refusal removed, the same test returned 2 with `Design: expected … TICKET QUESTION PROPOSAL OPTION` and rolled back the round. After the `start()` change, it returned the new terminal `t10`, kept the mockups-only line, and stayed in the `design` stage.

The seven focused CLI tests passed. Coverage includes a finished design round, a granted fix round sent to an idle design terminal, an unchanged real-build round using its current pick, and refusal to record or start a real build with the mockups-only line. The CLI tests use fake Docket and Herdr. No live runner or browser check was run. `docket check` in the main checkout returned `valid: true` with existing records warnings.

## Review findings

- Standards: no findings. The diff uses the existing lifecycle and approval checks and changes only the two approved production sites. No unrelated cleanup.
- Spec: no findings. Finished and idle cases use the standard round checks. The first launch, real-build pick rules, and design stage are preserved. Docket, the factory manifest, and `closeout.py` were not changed by this ticket.
- Risk: no open findings. The safety check is that only an exact recorded mockups-only Design value permits mockups in a continuation. The CLI tests prove a product round retains its pick and does not launch or send with a mockups-only brief, while a mockup round keeps its own Design value. No loop format changed.

## Final gate

Implementation: `9683fc71562ade46f1f3a1e7b2a040a75b6d2364`. All five gates passed there after a main-checkout lock retry. At the coordinator's request, merged local main `b2dfd46f6263d709dd4821e8eef1d1f0f6f1d40a` without conflicts and ran all five again at HEAD `c019aa26618e3fb3cdeb8e6cf1b55c89e4aaad23`:

```bash
cd ~/dev/utils/skills
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.53 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

`hc wait t5t4` returned exit 0. Output:

```text
check_gate sk-xr6.53: ok
gates fix/sk-xr6.53-design-fix-round: ok
```

`builds/sk-xr6.53/gates.json` records all five exits as 0 at that HEAD. Worktree is clean. Gate terminals `t5sb`, `t5sd`, and `t5t4` have exited. No test sessions or preview were started. No implementation work remains. Publication is with the coordinator.
