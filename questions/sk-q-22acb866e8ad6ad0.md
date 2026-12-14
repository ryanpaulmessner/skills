---
{
  "id": "sk-q-22acb866e8ad6ad0",
  "ticket": "sk-d3m",
  "title": "Coordinator launch: build it with these defaults?",
  "kind": "confirm",
  "options": [],
  "recommendation": "yes",
  "asked_by": {
    "name": "skills",
    "address": "t75"
  },
  "status": "answered",
  "created": "2026-12-13T23:10:31.699322634Z",
  "answered": "2026-12-13T23:12:20.743816122Z",
  "answer": "accept"
}
---

sk-d3m is marked Go but had open points. I propose these defaults in place of a spec interview: (1) a script in the dispatch skill, run as 'coordinator-start <repo path>' (linked into ~/.local/bin like devserve), no docket verb and no Herdr template; (2) it opens a Herdr space named after the repo, in the repo's main checkout, running Claude Code, labelled role=coordinator; (3) its opening instruction is: run orient, then act on the go queue and report; (4) if a live terminal labelled role=coordinator already exists for that checkout it starts nothing and focuses that one; (5) no handoff file is needed to start: orient reads live state, and a standing handoff is read only if one exists; (6) the dispatch skill gets one short table saying what to do on each docket line: ready (one or many ids), question answered or reopened, pull request merged. Accept to build it this way; decline and I will run a short spec interview with you instead.

## Evidence
- "sk-d3m"

## History
- {"at":"2026-12-13T23:12:20.743816122Z","action":"accept"}
