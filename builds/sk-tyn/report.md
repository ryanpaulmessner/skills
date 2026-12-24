# sk-tyn build report

## What changed

`skills/dispatch/scripts/go-state.py` lists a stopped research build under `send_back` with the ticket ID and review question ID when the latest review sent the current report back. Both paths remove that report from `unreported` and keep the existing `needs_attention` entry. A newer fix-round report still shows up under `unreported` until it is submitted for review.

`skills/dispatch/scripts/test_go_state.py` pins the two Docket response shapes and checks that a newer report and a superseded verdict remain reportable. No Docket files changed.

## Evidence and Docket follow-up

The installed Docket reproduced the issue in a scratch repo with a seeded owner verdict and stubbed Herdr and GitHub reads. `docket stalled --json` returned this excerpt, with the scratch root shortened:

```json
{
  "board": "work",
  "tickets": [{"id":"test-1","title":"Read me","accounted":{"kind":"turn_ended","terminal":"t8"}}],
  "needs_attention": [{"id":"test-1","kind":"turn_ended","terminal":"t8"}],
  "unreported": [{"id":"test-1","report":"<scratch>/builds/test-1/report.md"}],
  "unreported_reason": null
}
```

`docket ready --go --json` returned `status: "in_progress"`, `pickup: "turn_ended"`, and `stale_claim: true`. Neither response named the review. `docket question ls --json` returned `kind: "review"`, `status: "answered"`, and `answer.review.decision: "send_back"` with a section comment. Docket's `stalled/board.rs::unreported` only checks for open questions. Its `tests/stalled.rs::reports_require_a_stopped_terminal_and_an_unpublished_current_round` pins the stopped-report shape, and `tests/review.rs::a_build_reads_its_send_back_comments` pins the verdict.

Before the fix, both `go-state.py` paths returned the old report in `unreported`. The legacy test failed at that assertion; disabling the current-board question read reproduced the same failure in its test. After the fix, the scratch replay returned `send_back: [{"id":"test-1","question":"test-q-d52047be8185318a"}]` and `unreported: []` on both paths. `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py` passed all 54 tests.

For Docket's coordinator: expose the answered review question ID and its report or round in the stalled board. The current verdict does not identify the report it reviewed. Dispatch compares report modification time with answer time so it does not hide a subsequent fix-round report. Editing the old report in place after the verdict can make it appear new.

## Review notes

- Standards: Ready. The diff stays in the two permitted Python files and classifies existing records without adding a workflow or changing how records are written. No Critical or Important findings.
- Spec: Ready. Both readers use the latest review, keep the existing stopped-build wake, and show the review ID. The current board reads questions only if report candidates remain. No Critical or Important findings.
- Risk: Ready. `send_back` is optional, and the existing `needs_attention` row keeps its shape. The CLI replay and regression tests prove that a later report still reaches close-out. The modification-time limitation above remains until Docket can identify the reviewed report directly. A real owner click was not exercised, as specified in the brief.

## Final gates

Passing HEAD: `fc9c2e0ba8401b136ebff18650e09e1a59dc917f`. The worktree is clean. `builds/sk-tyn/gates.json` records exit 0 for all three commands in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

`closeout.py gate sk-tyn` printed `check_gate sk-tyn: ok` and `gates fix/sk-tyn-sendback-read: ok`. Gate terminal `t377` exited 0. No interactive test sessions or previews were started.
