# sk-xr6.45 — Answerer result contract

`factory/workers/answerer/worker.md` and decision 10 in `docs/specs/factory-runner.md` define the result for runner rows 14–16. `skills/dispatch/scripts/validate_result.py` now accepts `answerer <file>`. Verdict and recovery formats are unchanged. No changes to Foreman.

## Contract for Foreman

The result file is one UTF-8 JSON object at the packet’s result path. No departure from Foreman’s requested fields or outcome names. Exact examples (one file per outcome):

```json
{"outcome":"answered","answer":"Use the existing parser.","citation":"docs/specs/parser.md#parser-selection"}
```

```json
{"outcome":"owner","question_id":"sk-q-0123456789abcdef"}
```

For `answered`, `answer` and `citation` must be nonblank strings. The worker cites an approved path or ticket reference, with the relevant section when available. For `owner`, the worker files a Docket `text` question on the build’s ticket and writes the returned ID. The ID must have a Docket project prefix (a lowercase ASCII letter followed by lowercase ASCII letters, digits or underscores), `-q-`, and 16 ASCII hex digits. Each object has only the keys shown. Duplicate keys, invalid JSON, and mixed or missing outcome fields are refused.

`validate_result.py answerer <file>` exits 0 and prints the validated JSON object on stdout, preserving the field values. File or validation errors exit 1 with a diagnostic on stderr and no JSON on stdout. The validator does not call Docket or check that the citation actually supports the answer. Foreman still needs to check that the question belongs to the build’s ticket and is currently answered before relaying `answer.write`.

## Evidence

- RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py -k answerer` failed at the CLI seam: `argument kind: invalid choice: 'answerer'`. A second red run with `-k invalid_docket_question_ids` saw malformed IDs return 0 before the lexical check was added.
- GREEN on the final HEAD: `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py`: 10 tests, `OK`. It exercises both accepted outcomes, missing/blank/wrongly typed fields, unknown outcomes, mixed and extra keys, malformed IDs, and invalid or ambiguous JSON. The same suite runs the existing verdict and recovery CLI tests.
- Worker reference lookup: 5/5 fresh read-only pi sessions found the packet result path, exact keys for both outcomes, `text`/`answer.write`, and the validator invocation. No question was filed. Test terminals `t5j2`, `t5j3`, `t5j4`, `t5j5`, `t5j6` were stopped; removal is for the coordinator.
- `docket check` in the main checkout reported `valid: true`, no errors, and unrelated ticket warnings. `git diff --check` passed, and the worktree is clean.

## Review findings

- **Standards — Ready.** Reused the existing JSON and required-string checks, with a separate reader for the new shape. The reader is stateless and does not change the runner’s state machine. No findings. Unrelated parser refactors were outside scope.
- **Spec — Ready.** Both outcomes match the ticket and Foreman request. The worker requires `text` on the owner branch, and the spec identifies `answer.write`. No findings. The Foreman relay implementation was outside scope.
- **Risk — Ready.** Safety fact (level 4): at the shipped CLI seam each accepted object is returned unchanged as JSON, mixed or malformed input emits no result, and existing verdict and recovery cases still pass. The lexical ID check matches Docket’s `valid_question_id` and prefix syntax without reading the shared store. The focused CLI suite is the cheapest recheck. No open findings. Live question filing, citation correctness, and end-to-end relay were not exercised.

## Final gates and remaining work

Implementation commit: `7383d81da1e2cdfc4ca573c8938fc34540e81f8a`. The first gate (`t5j9`) exited 0 on that commit. After the coordinator announced the tip move, merged pinned main `350008900524e0ac9defdf083e8e1f14ac1a08a9` without conflicts. Final passing HEAD: `1a5a7af1c66624c4897fc6e49d6d5406fef3e28a`. The diff from updated main contains only the four scoped files.

Ran from `~/dev/utils/skills` in Herdr `t5m5`; the gate ran each command in the build worktree:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.45 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

All five commands exited 0 in `builds/sk-xr6.45/gates.json`, pinned to the final HEAD. Terminal output (exit 0):

```text
check_gate sk-xr6.45: ok
gates feat/sk-xr6.45-answerer-result: ok
```

No remaining build work in skills. Foreman still needs the pin bump and verification of rows 15–16 against the real CLI, including question ownership, current status and relay.
