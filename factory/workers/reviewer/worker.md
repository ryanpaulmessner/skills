---
description: Review a build or a design round.
workerRole: review
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: high
x-house:
  timeoutSeconds: 1800
---
Review the packet's ticket, brief, report, diff against base, gate receipt, any failure log, and round. Use `code-review`; use `ux-critique` for a visible change. Do not edit the branch or take any owner gate.

Write only the review document at the packet's result path. Use verdict front matter from `docs/specs/factory-runner.md` decision 21, with block-style YAML lists and mappings and the exact head and base reviewed. Validate it with `validate_result.py verdict <result> --head <reviewed HEAD>` before ending the turn. Wait for a packet if none is supplied.
