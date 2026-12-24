# sk-xr6.59 — Identify the ask on a recovery hold

## Foreman handoff

`factory/workers/recovery/worker.md` now tells the worker to return the exact question or step ID it filed on the build's ticket. `python3 skills/dispatch/scripts/validate_result.py recovery RESULT` validates and emits the record as JSON:

```json
{"outcome":"owner","reason":"Needs owner input","evidence":"Filed the question on this ticket","waits_on":"sk-q-0123456789abcdef"}
```

`waits_on` is required for `owner`. Its value must be `<prefix>-q-<16 hex digits>` or `<prefix>-s-<16 hex digits>`, with the same prefix and hex rules as answerer `question_id`. An invalid result exits 1 with no JSON. The validator checks spelling, not existence, ticket ownership, or outcome. `resume` still needs `resume_at`; `abandon`, verdicts, and answerer results are unchanged.

| Row | Foreman contract |
| --- | --- |
| 38 | `held / recovery_owner / agent / held / wait`: use the validated `waits_on` as the ask ID for this hold. Keep it tied to this build when reconstructing the hold. |
| 39 | `held / [owner_released, owner_answered] / owner / return_to / log_recovery`: check that no active Docket hold remains. For `owner_answered`, verify the exact question was answered or the exact step was marked done. Look up the recovery result's `waits_on`, or the hold's linked ask if no recovery owner result exists. An unrelated outcome or a vanished hold alone is not proof. An explicit owner release is a separate observation, not a runner request to release. |
| 34 | Unchanged. Do not synthesize `abandoned` from instruction text or a worker's `abandon` result. |

Rows 38–39 now document the observation contract in `factory/factory.yaml` and `docs/specs/factory-runner.md`; event names, transitions and effect names are unchanged. Foreman still needs to implement and verify the correlation. Deploy the worker and validator together: legacy `owner` results without `waits_on` now fail closed. Do not recover missing IDs by parsing evidence prose.

## Left for Docket

Dispatch gives the owner the exact phrase `resume <ticket>` but no equivalent phrase for abandonment. Docket's existing abandonment detection in `crates/docket-core/src/doc/loop_record.rs` recognizes a receipt written after retirement; it cannot authorize the retirement in row 34. Docket needs a durable, owner-authored action recorded before retirement, for example a typed abandonment instruction with a unique ID, the ticket and current build identity, and the owner's reason. The reader can then expose that type and Foreman can reject stale or already handled records. No producer, instruction kind or free-text matcher was added here.

## Evidence and review

- **RED → GREEN:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py -k owner_recovery_requires_ask_id` first failed `0 != 1`: an `owner` result with the ID in prose only passed. `-k malformed_recovery_ask_ids` also failed all seven cases with `0 != 1`. After the fix, the full validator module passed 12 tests, including exact JSON round-trips for a question and a step, refusal of malformed IDs, and unchanged verdict, answerer, `resume` and `abandon` behavior.
- **Instruction CLI:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py -k instruction` passed 2 tests. A bare `abandon a-1` and prose mentioning abandonment both remain `ordinary` on an empty board. This is a regression check, not a new kind.
- **Standards — Ready:** Reviewed against `294f39eed2995a17b6c57935484dbd6220c9ece0` and isolated the slice from the merged main changes. The validator reuses the existing question pattern and adds a step pattern; no lifecycle branches or storage changes. `git diff --check` passed. No Critical or Important findings in the slice.
- **Spec — Ready for this slice:** Rows 38–39 and the worker agree on `waits_on`; row 34 was left alone as directed. Verified the no-match path through the CLI. Foreman's executor and the Docket producer are out of scope. No Critical or Important findings in the slice.
- **Risk — Ready for coordinated rollout, proof level 4:** The CLI rejects missing and malformed IDs without emitting a result. Non-owner format tests still pass. Real ask association, restart, and Docket hold clearance were not exercised; those checks belong to Foreman. Separate finding reported to the coordinator: main's sk-xr6.50 added `writing_design_question` and `filing_design_question`, but the existing recovery `resume_at` allowlist lacks both. The CLI refused `filing_design_question` with `resume_at must name a runner state`. Left unchanged per the brief.
- `docket check` in main returned `valid: true`, no errors, with existing record warnings. No browser work or scratch Pi sessions. Pre-commit stage-log verifier terminal `t5t1` exited 0: 826 NoFaults and 3,115 OneFault distinct states, zero rule breaks, and all 16 mutants caught. The model does not prove ask correlation.

## Final gates

Implementation: `1147f7ec4fe577f23d649ae9aa0f5f4290f5a95d`. Merged local main `b2dfd46f6263d709dd4821e8eef1d1f0f6f1d40a` as directed. Passing HEAD: `a7fddef0a386b1b1e60b9f6c0957ecbaf954d992`. Worktree clean.

Ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.59` from the main checkout in `t5t5`, with one `--gate` per command below in order. `builds/sk-xr6.59/gates.json` pins the passing HEAD and exit 0 for each command:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

`hc wait t5t5` returned exit 0. Terminal output:

```text
check_gate sk-xr6.59: ok
gates feat/sk-xr6.59-typed-owner-facts: ok
```
