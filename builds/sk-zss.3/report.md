# sk-zss.3 — Head-bound gate and review checks

## Changed

- `loop_record.py` appends `kind: check` rows with the agreed wire keys. Checks do not move the stage. A review verdict and its stage move share a locked append and the existing retry path.
- `closeout.py` records gate pass/fail for standalone `gate`, publish runs and reruns, and `regate`. `regate` names the actual trial-merge SHA. A carried gate pass names the published head and includes `tested` only if different. A tree-changing merge reruns the gates instead. The shared gate path also covers tip-merge callers; queue probes are not gate receipts.
- `launch.py` records review pass at the move to publish or try-it, and findings or sent-back at the corresponding round. A later base move does not inherit the review verdict. Pre-factory loops with no stage moves still skip logging.
- Integrated main at `02bea9ac00154fcd680a4c8394c3e8694f264619` (includes #241 and #243). Docket's reader, merge approval rules, and `HEAD_MOVES` are unchanged.

## Evidence

- Red → green: standalone gate initially produced no check; publish initially logged only the gate check, not the review verdict; `round --sent-back` initially produced no verdict; stage retry initially dropped the planned verdict. Focused tests now cover all four, plus unchanged-tree carry, changed-tree reruns, no-head refusal, trial-head regate, fix rounds, try-it ordering, and old/new log parsing and tally.
- `nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py`: exit 0; caught all 11 mutants, including failed-write recovery and the new main review-start/sent-back cases (terminal `t3gw`).
- `docket check` in the ticket checkout: `valid: true`, zero errors. `git diff --check 02bea9a...HEAD`: clean.

## Review notes

- **Standards — Ready.** The review exit table declares the effect; the existing state-machine executor, loop lock, and Docket stage confirmation/retry still coordinate the writes. No open findings. Unrelated incoming-main changes were not reviewed as ticket work.
- **Spec — Ready.** Fixed the retry gap found during review: if logging failed before entering or leaving review, the planned verdict would have been lost. The retry now keeps the verdict and head with the move; the CLI half-write recovery test confirms one check and no extra stage-move `head`. No open findings. Docket reader and merge rules were out of scope.
- **Risk — Ready.** The load-bearing fact is that checks are additive to the existing wire log, not stage moves. Scratch CLI tests prove an old log and a mixed log give the same tally/current stage, and a half-written review-to-try-it move can recover the matching verdict. The moved-base test proves a gate rerun does not carry review approval. No live typed merge was performed; no browser surface changed.

## Final gate

Passing HEAD: `dff84492a2577d60f6db577c307d33c8f54324e1` (clean worktree).

```sh
(cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.3 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Output (terminal `t3fx`, exit 0):

```text
check_gate sk-zss.3: ok
gates feat/sk-zss.3-check-entries: ok
```

`builds/sk-zss.3/gates.json` records all five commands with `exit: 0` and the passing HEAD above.

Commits: `7f7ec24` (check writers and tests), `2957cf2` (fix-round evidence test), `dff8449` (main integration and sent-back verdict). No build work remains; publication belongs to the coordinator. No child agents were launched. Finished plain command terminals: `t32q`, `t32x`, `t32z`, `t33h`, `t33j`, `t3fx`, `t3gw`.
