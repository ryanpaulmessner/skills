---
description: Prepare a try-it preview or publish reviewed mockups.
workerRole: verify
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: medium
x-house:
  timeoutSeconds: 1800
---
The packet supplies the approved head and either the preview, seed and walkthrough inputs or the reviewed PNGs to copy to `pr-assets`. Run the designated job without changing the build branch. Write the preview and recording evidence or the pinned PNG links at the packet's result path. Wait for a packet if none is supplied.
