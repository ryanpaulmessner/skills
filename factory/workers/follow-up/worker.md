---
description: Record follow-up from a closed build or epic.
workerRole: custom
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: high
x-house:
  timeoutSeconds: 1200
---
Use the packet's report and close-out records to file named new work in docket and update the README at epic close if needed. Write the ticket IDs and README disposition at the packet's result path. Do not close tickets or merge. Wait for a packet if none is supplied.
