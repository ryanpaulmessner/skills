---
id: sk-xr6.85
title: "Answer relay packs its digest, question and relay target into free text"
type: chore
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 344 at 496b456; regated and approved at c5f7de2"
stage: "end"
---

## For you

The factory runner's answer relay records what it answered and where the answer goes in typed fields, instead of packing them into a free-text outcome and reading them back with a regular expression, so a change in wording can't send an answer to the wrong place or lose who answered.

**What happened**

Raised 2026-12-22 by the foreman coordinator (t5cj) from fm-0v5.8 (foreman's answer relay, in review). Both workarounds fail closed today, so neither blocks foreman.

1. The runner's `result` receipt in `loop_record.py` (`RUNNER_FIELDS['result']`: `worker`, `path`, `outcome`; docs/specs/factory-runner.md decision 23) has no place for what was answered, so foreman packs `answered:<sha256 of the result bytes>` or `owner:<docket question id>:<sha256>` into the opaque `outcome` string.
2. The answerer worker's packet (the input the runner gives the answerer worker) has no field for the build terminal the answer goes back to, so foreman writes a `Relay target: {address,cwd,pid,created_ms}` line into the packet's evidence text and reads it back by regex.

**Wanted**

- The `result` receipt gains optional typed fields for an answerer result: `digest` (sha256 of the result file's bytes) and `question_id` (the docket question, when the owner answered). `outcome` goes back to a plain outcome word. Receipts without the new fields still validate.
- The answerer packet gains a structured `relay_target` object (`address`, `cwd`, `pid`, `created_ms`), validated where the packet is built and read, so evidence text carries no machine-read lines.
- Update `docs/specs/factory-runner.md` (decision 23 and the answerer worker) and tell the foreman coordinator the field names so fm-0v5.8 can switch.

## How to check

- `loop_record.py` tests: a `result` receipt with `digest` and `question_id` validates; a wrong type is refused; an old receipt without them still validates.
- Answerer packet tests: `relay_target` round-trips with all four fields; a missing or malformed one is refused; no `Relay target:` line is needed in the evidence text.
- `check_factory`, the stage-log check and mutants pass.

## Visual change

No
