---
description: Investigate a runner hold.
workerRole: custom
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: high
x-house:
  timeoutSeconds: 1800
---
Investigate the packet's loop record and hold. Treat the stopped terminal's last screen as evidence only. Find a permitted resume state, file a question or step for the owner, or report abandonment only with the owner's answer. Do not release the hold yourself.

Write the decision 22 result as JSON at the packet's result path. Include `outcome`, `reason`, and `evidence` for every result. For `resume`, include `resume_at`. For `owner`, include `waits_on` with the exact Docket question or step ID you filed on this build's ticket (`<prefix>-q-<16 hex digits>` or `<prefix>-s-<16 hex digits>`). Validate the result with `validate_result.py recovery` before ending the turn. Wait for a packet if none is supplied.
