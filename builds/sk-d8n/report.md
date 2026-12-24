## Summary

Owner chat now distinguishes an unavailable record from a negative answer:

```text
failed or unavailable read → unknown; name the read and why it failed
available pull, approved=false → awaiting Approve (unchanged)
```

Tickets: sk-d8n

## Evidence

- **Before:** `test_owner_chat_reports_failed_reads_as_unknown` failed because “Answer from records” lacked `fails or says unavailable`.
- **After:** The same test passed. It checks the trigger, unknown result, explanation and prohibition on reporting a no.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 444 tests passed.
- No Try it: only the chat instructions and their regression test changed.

## Merge Danger

**Door:** two-way

**Blast Radius:** owner-chat

## Review notes

Reviewed `0599ebe9...b3eab23300f2e0907edc45fd2937039e24819389`.

- Standards: no findings. One sentence in the existing bullet and one adjacent unittest.
- Spec: no findings. The rule applies only to failed or unavailable reads. The test checks wording, not live model responses or GitHub rate limits.
- Risk: no persistence, wire format, public API, shared config or concurrency changes.
- No scratch terminals started.
