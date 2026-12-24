# sk-xr6.50 — File the pictured question before retiring the design round

## Changed

The runner table now starts the draft writer, files the reviewed pictured question through dispatch, then retires the mockup round after an open question has been read back for every ticket. The writer stays draft-only. `closeout.py check_retire` and the coordinator’s `closeout.md` instructions were not changed by this ticket.

Before and after for Foreman (`factory/factory.yaml` → `x-runner`):

| Version | Spec row | From | Event | Source | Guard | To | Ordered effects |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before | 7 | `design_review` | `verdict_pass` | `agent` | — | `design_pick` | `retire_design_round`, `start_design_question_writer` |
| After | 7 | `design_review` | `verdict_pass` | `agent` | — | `writing_design_question` | `start_design_question_writer` |
| After | 7a | `writing_design_question` | `design_question_written` | `agent` | — | `filing_design_question` | `file_design_question` |
| After | 7b | `filing_design_question` | `design_question_open` | `runner` | `clear` | `design_pick` | `retire_design_round` |

Both new states belong to `design`. Rows 6, 8 and 9 retain their behavior. The two inserted rows shift later YAML array positions; their spec row numbers remain unchanged.

From the ticket repo’s main checkout, run once per design ticket after receiving its current-round writer draft:

```sh
python3 "$D/file-design-question.py" TICKET --draft DRAFT.json --report REVIEWED-REPORT.md
```

`D` is the dispatch scripts directory. Pass `--supersedes QUESTION` on a revision. The writer’s JSON is `title`, `ask`, `design_options` (ordered option → change → named `after` and optional shared `before`), and optionally `recommendation`. The script forwards the options and their ordered, distinct reviewed images to Docket. Exit 0 emits `{"ticket": "TICKET", "id": "QUESTION", "status": "open"}`. Emit `design_question_open` only after that confirmation for all tickets. A nonzero exit takes the hold path, not retirement. Row 7b calls `closeout.py retire TICKET --design-round`, never `--discard-design-branch`.

## Evidence

- Table RED: `python3 -m unittest discover -s scripts -p test_check_factory.py -k files_an_open_question` failed on `verdict_pass`: `['retire_design_round', 'start_design_question_writer']` instead of `['start_design_question_writer']`. After the table change, the module passed (37 tests; 38 after integrating the sibling’s test). `python3 scripts/check_factory.py`: 11 stages, 9 workers, 0 errors.
- CLI RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_file_design_question.py` failed on the stub’s exit 1 instead of a confirmed open question. GREEN: 4 tests passed, covering successful filing, rejection of unpinned/unreviewed images before writing, exact reuse/conflict, and refusal if the fresh read is not open.
- Real Docket scratch probe (`--draft draft.json --report report.md`, ticket `demo-8py`): `{"ticket": "demo-8py", "id": "demo-q-2c63dc6858601000", "status": "open"}`. Rerunning returned the same ID; `docket question ls --json` showed exactly one open pictured question with the expected options and evidence. Only the unrelated GitHub open-PR lookup was stubbed (empty list); this unregistered scratch repo does not notify the owner. The live repo was not used to file a test question.
- `docket check` in main: valid, 0 errors; existing warnings about uncommitted records and claims. `git diff --check b70f38a...HEAD` passed; worktree clean.

## Review notes

- **Standards:** No open findings. The state-machine-skeleton principle puts writing, filing and retirement behind separate declared events rather than hiding a continuation inside retire. Resolved a sibling merge conflict in `scripts/test_check_factory.py` by retaining both tests and using the sibling’s existing parser import.
- **Spec:** No open findings in this repository. Diagnostic is now falsifiable at the table seam, the writer still drafts only, and retirement keeps its independent proofs. No changes to the findings or owner-pick rows. Foreman still needs to adopt the states, result events and filing adapter; its live runner was not modified or exercised here.
- **Risk:** No open blocking findings. The safety check is the fresh read of the same proposal and open ID, rather than trusting the write’s exit status. The scratch CLI confirmed the exact-payload retry, and the CLI tests showed conflict and non-open reads fail closed. If an owner answers before the fresh open read, that invocation refuses and the runner must recover rather than assume retirement is authorized. The existing retire guard still verifies actual `pr-assets` images; file-time validation binds the draft to the reviewed report and Docket checks origin. The scratch probe did not exercise GitHub image reachability or live Foreman recovery.

## Commits and final gate

- Implementation: `02dc23476de05be65d6e67cd3eb8de34921b4cde`.
- Passing HEAD after the coordinator’s two local-main rounds: `277a4352c65b9b38efdea54d377fd3c0cf6a08d0`, base `b70f38a729e906137362430bcf57ffdf4a0b83b3`.
- `builds/sk-xr6.50/gates.json` in main records these exact commands in order, all exit 0 at that HEAD:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

`closeout.py gate` terminal `t5rm`, exit 0:

```text
check_gate sk-xr6.50: ok
gates fix/sk-xr6.50-file-design-question: ok
```

The final gate inherited `nice -n 19` and a build-private Java/Python temp directory. A preliminary mutant run in shared `/tmp` hit a TLC standard-module file race; isolation passed without code changes. Gate terminals for coordinator cleanup: `t5qq`, `t5qr` (main checkout lock busy; no tests ran), `t5qv` (all seven passed at the prior HEAD), `t5rm` (all seven passed at final HEAD). No browser, preview or child-agent sessions were required.
