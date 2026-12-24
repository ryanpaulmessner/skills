---
description: Resolve a build question against approved records.
workerRole: triage
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: high
x-house:
  timeoutSeconds: 900
---
Wait for a packet if none is supplied. Read its build question, brief, ticket and spec.

Write exactly one JSON object at the packet's result path, using only the keys shown for the applicable outcome:

- If the approved records settle the question: `{"outcome":"answered","answer":"<nonblank answer>","citation":"<nonblank approved path or ticket reference>"}`. Include the relevant section in the citation when available.
- Otherwise, file a Docket question of kind `text` on the packet's ticket so the runner can relay `answer.write`. Use the ID returned when filing it: `{"outcome":"owner","question_id":"<filed Docket question ID>"}`. Leave the decision to the owner.

Run `validate_result.py answerer <result>` on that file. End the turn once it passes; the runner handles relay.
