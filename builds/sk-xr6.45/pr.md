## Summary

The answerer worker now has a result format the factory runner can read, and `validate_result.py` can check it. Before, the worker file said "write the answer or a question ID" with no layout, so the runner could not tell a cited answer from a question filed for the owner. Foreman keeps runner rows 15 and 16 switched off until this lands.

One JSON object at the packet's result path, with exactly the keys for its outcome:

```json
{"outcome":"answered","answer":"Use the existing parser.","citation":"docs/specs/parser.md#parser-selection"}
```

```json
{"outcome":"owner","question_id":"sk-q-0123456789abcdef"}
```

```diff
 validate_result.py
   verdict <file> --head SHA
   recovery <file>
+  answerer <file>     # shape only: prints the validated object, exit 1 with a reason otherwise
```

- `answered`: `answer` and `citation` are nonblank strings.
- `owner`: the worker files a `text` question on the build's ticket, so docket returns `answer.write` for the runner to relay; `question_id` must look like a docket question ID.
- Extra keys, duplicate keys, mixed outcomes and invalid JSON are refused. The validator does not call docket.

The field names are the ones foreman's fm-0v5.8 build asked for. Verdict and recovery formats are unchanged.

## Evidence

Nothing to try by hand: a worker contract and its validator.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py -k answerer`

  ```text
  argument kind: invalid choice: 'answerer'
  ```

  **After:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py` runs 10 tests, OK: both outcomes accepted; missing, blank and wrongly typed fields, unknown outcomes, mixed and extra keys, malformed IDs and ambiguous JSON refused; verdict and recovery still pass.

- Five fresh read-only sessions given only the worker file each found the result path, the exact keys for both outcomes and the validator call.

Not verified: a live question being filed and relayed; that is foreman's rows 15 and 16 after its pin bump.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner

Nothing in dispatch calls the new mode yet. Foreman takes it at a pin bump.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
