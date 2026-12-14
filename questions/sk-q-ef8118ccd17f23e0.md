---
{
  "id": "sk-q-ef8118ccd17f23e0",
  "ticket": "sk-nda.1",
  "title": "New name for the foreman skill?",
  "kind": "choice",
  "options": [
    "Rename the skill to 'tickets'; keep FOREMAN_SESSION as it is for now and file its rename separately",
    "Rename the skill to 'tickets' and rename FOREMAN_SESSION in the same change (devserve accepts the old name for a while)",
    "Keep the name 'foreman' until the last repo leaves foreman tickets; only fix the wording inside the skills"
  ],
  "recommendation": "Rename to 'tickets', leave FOREMAN_SESSION for a separate ticket: the skill rename is text only, while the variable is an interface running builds use.",
  "asked_by": {
    "name": "skills",
    "address": "t75"
  },
  "status": "answered",
  "created": "2026-12-13T23:10:31.653550878Z",
  "answered": "2026-12-13T23:12:13.442017241Z",
  "answer": {
    "pick": [
      "Rename the skill to 'tickets'; keep FOREMAN_SESSION as it is for now and file its rename separately"
    ]
  }
}
---

sk-nda.1 is marked Go: remove foreman wording from the 18 skills that have it. One choice changes what gets built. The skill named 'foreman' now mostly explains docket tickets and document paths; other skills refer to it by name, and so do AGENTS.md files in several repos. The preview-owner variable FOREMAN_SESSION is a separate name used by devserve, dispatch and build briefs.

## Evidence
- "sk-nda.1"

## History
- {"at":"2026-12-13T23:12:13.442017241Z","action":{"pick":["Rename the skill to 'tickets'; keep FOREMAN_SESSION as it is for now and file its rename separately"]}}
