---
{
  "id": "sk-q-4c5dc3fd3d09e202",
  "ticket": "sk-nda.10",
  "title": "A guard refuses the build's edit to the tickets skill because the text contains --owner. How should the edit land?",
  "kind": "choice",
  "options": [
    "The coordinator applies the build's patch to that one file from its own session, reviews it, and commits it on the build's branch",
    "The build rewrites its change so no edited text contains the flag (the existing sentence stays as it is)",
    "Wait for the guard to be fixed in dotfiles first"
  ],
  "recommendation": "The first: the text is documentation, I review it anyway, and the guard still protects records. I have reported the false positive to the dotfiles coordinator either way.",
  "asked_by": {
    "name": "skills",
    "address": "t75"
  },
  "status": "answered",
  "created": "2026-12-14T01:53:37.731164524Z",
  "answered": "2026-12-14T01:57:24.655112217Z",
  "answer": {
    "pick": [
      "Wait for the guard to be fixed in dotfiles first"
    ]
  }
}
---

The sk-nda.10 build (pi) is rewriting skills/tickets/SKILL.md. The house guard's file check refuses any edit whose text contains the flag --owner, even in prose; I reproduced it: text 'docket check --clean-go --owner' is refused, the same sentence without the flag is allowed. That file already has a sentence with the flag, so an edit that touches it cannot be made by a build. Nothing was bypassed. The build is finishing everything else and will leave the blocked change as a patch file.

## Evidence
- "sk-nda.10"

## History
- {"at":"2026-12-14T01:57:24.655112217Z","action":{"pick":["Wait for the guard to be fixed in dotfiles first"]}}
