# sk-uht build report

## What changed

- `factory/factory.yaml` maps `go` → `go`, `design` → `design-question`, and `pull-approve` → `approve` through the gate-level `x-approval` key. The factory check rejects missing, duplicate, and unknown kinds and identifies the kind in the error. Gates in nested stages also count.
- When `launch.py start` moves from a finished mockup round into a real build with an approved design pick, the `design → build` entry in `loop.md` records `"gate": "design-question"`. Dispatch reads the gate name from the checked factory. The stage graph, approval flow, and owner-facing text are unchanged.
- As agreed with the coordinator, questions and steps do not carry a gate: docket exposes no field for one. `launch.py` uses the pick; it does not file the question. Possible docket follow-up: add optional gate metadata to questions and steps so dispatch can attach it at filing time without changing their titles or evidence.

## Evidence

- The factory CLI accepted the real factory, rejected a missing design gate naming `design`, and rejected two Go gates naming `go`. The checker suite also covers an unknown kind and a duplicate in a nested stage.
- The launch regression (`python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k real_build_after_a_design_round`) failed with `None != 'design-question'` without the writer change. It passed with a verified pick and the gate recorded on the stage entry.
- `test_docket_can_read_a_stage_entry_with_a_gate` passed against the installed docket binary in a temporary repo. Docket still reads the typed transition and preserves the added key in the raw JSON.
- Three unrelated model step-up tests failed on the brief base (`94d3a91`). With coordinator direction, merged `main` at `7743fb0`, which includes `c8f2acc`; all three passed afterward. No local changes to their expectations.

## Review notes

- **Standards — Ready.** Uses the existing stdlib checker and append-only stage writer; no new transition mechanism or dependency. Reviewed against `94d3a91`, separating changes inherited from main. No open findings.
- **Spec — Ready.** Exactly one gate per approval kind; missing and duplicate kinds are named. Found and fixed a nested-stage loophole in the count. The design gate is logged on the approved design-to-build transition, per the coordinator's decision. Filing metadata in docket is left to possible follow-up.
- **Risk — Ready.** The configuration change uses the schema's existing `x-` extension point. The persisted change is additive and does not alter the stage keys, locks, or docket stage updates. The real-docket read test proves the new field survives that boundary. A live owner approval was not filed or exercised; tests use scratch records only. No browser or preview work was required.

## Commits and final gates

- `76494ca` factory approval mapping and checks
- `8cbfc0d` merge of main at `7743fb0`
- `e77d7ff` nested-stage coverage and missing-gate test
- `a640491` design gate in the launch stage log

Passing, clean HEAD: `a64049101586380fcbd8c40f97c0dd496bc25207`. Recorded by `closeout.py gate sk-uht` in `builds/sk-uht/gates.json`, with these exact commands in order (all exit 0):

1. `python3 scripts/check.py`
2. `python3 -m unittest discover -s scripts`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final output: `check_gate sk-uht: ok` and `gates feat/sk-uht-approval-gates: ok`. `docket check` also reported `valid: true`, no errors, and an unrelated close-out warning for epic `sk-i4k`. No test agents started. Gate terminal `t318` exited successfully; coordinator can remove it.
