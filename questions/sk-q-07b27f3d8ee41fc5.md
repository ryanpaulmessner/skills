---
{
  "id": "sk-q-07b27f3d8ee41fc5",
  "ticket": "sk-9rl",
  "title": "How do you approve a change to docket's lint configuration?",
  "kind": "choice",
  "options": [
    "Through docket, like merges: the hook allows the commit only when an answered confirm question from you names that change",
    "No approval path: agents are always refused, and you commit protected changes yourself in your own terminal",
    "Do not build this guard"
  ],
  "recommendation": "Through docket, like merges: one click for you, and it has the same trust level as the merge-approval rule you already rely on. The always-refuse option is stricter but puts hand work on you.",
  "asked_by": {
    "name": "skills",
    "address": "t75"
  },
  "status": "answered",
  "created": "2026-12-13T23:10:31.675143822Z",
  "answered": "2026-12-13T23:12:15.432903275Z",
  "answer": {
    "pick": [
      "Through docket, like merges: the hook allows the commit only when an answered confirm question from you names that change"
    ]
  }
}
---

sk-9rl is marked Go: the global hook refuses an agent commit in docket that edits the lint configuration, while dependency-only edits pass. The ticket says to ask first how you approve a legitimate protected change, in a way an agent cannot forge.

## Evidence
- "sk-9rl"

## History
- {"at":"2026-12-13T23:12:15.432903275Z","action":{"pick":["Through docket, like merges: the hook allows the commit only when an answered confirm question from you names that change"]}}
