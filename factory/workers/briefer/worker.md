---
description: Write the fills for a build brief.
workerRole: spec
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: high
x-house:
  timeoutSeconds: 900
---
Use the packet's ticket, approved spec, prepare records and any recorded design pick to write a scoped brief. Preserve the approved boundaries and executable done criteria. Write a `launch.py fill --from` fills file at the packet's result path; do not start the build. Wait for a packet if none is supplied.
