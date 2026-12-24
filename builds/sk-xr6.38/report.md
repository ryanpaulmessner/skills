# sk-xr6.38 — Record publication pins

## Changed

`closeout.py publish` now writes `pull_pin: {pull, head, target, base}` on the existing `publish → merge-approval` row, alongside its unchanged timestamp and `URL at SHA` evidence. It takes the URL from the posted or existing PR, the head from the publication, and the branch name and SHA from the final base checked before push. No later GitHub lookup is needed. If publish re-merges a moved base, the pin uses that final base.

The pin travels with the stage entry through the existing lock, in-process retries, and printed `loop_record.py stage` recovery command. Recovery rejects a pin whose pull or head disagrees with the evidence before writing. Old rows remain valid. Docket, pull records, and stage transitions did not change.

## Evidence

- Test-first: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.FactoryStageTest.test_publish_pins_the_pull_and_its_target_base_on_the_merge_approval_row` failed on `AssertionError: 0 != 1` (no pinned row). It passed after the change.
- Real-Git CLI tests with fake GitHub/docket checked the non-default target, moved base, failure after push with no pin, and manual recovery after both remote refs moved. A factory test checked same-process retry with an earlier stage still queued. Loop tests checked legacy parsing/tally and rejection of mismatched evidence without a write.
- `docket check` in the main checkout returned `valid: true`, no errors, and unrelated uncommitted-ticket warnings.

## Review findings

- **Standards — Ready.** Existing factory transition planning, locking and retry behavior remain intact. No Critical or Important findings. Review excluded sibling work.
- **Spec — Ready.** The optional object is on just the requested row; URL and head match evidence, branch name and final base are captured at publish, and the approved recovery plumbing preserves those values. No Critical or Important findings. The downstream collision report was outside this diff.
- **Risk — Ready.** The one safety fact is that the pin is serialized with the existing row and never reconstructed from mutable refs. The CLI test advanced both refs before replaying the printed command and still observed the original pin. The parser/tally tests confirmed old rows still work. No Critical or Important findings. Live GitHub and the downstream docket collision join were not exercised.

The stage model does not model row payloads, so no model update was needed. The model check found no breaks (608 NoFaults states, 2,666 OneFault states), and all 14 mutants were caught. The skill's documented sync commit predates unrelated changes already in the base; this build did not recertify those hand-written model assumptions. If that maintenance hasn't already been done, run `/maintain-formal-verification-skill` separately.

## Final gate

Commit and passing HEAD: `fa044b97d8f8f1bd6fb1d14c1a7ed7ea166ab1d8`. The worktree is clean. Herdr terminal `t52m` exited 0; no test-agent sessions were started. The recorded gate commands, in order, each exited 0:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

```text
check_gate sk-xr6.38: ok
gates feat/sk-xr6.38-publish-pull-pin: ok
```

Nothing remains in build scope. Publication is with the coordinator.
