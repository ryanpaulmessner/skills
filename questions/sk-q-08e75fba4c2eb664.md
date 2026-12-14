---
{
  "id": "sk-q-08e75fba4c2eb664",
  "ticket": "sk-2f2",
  "title": "Old worktree sk-worksync: keep or remove?",
  "kind": "choice",
  "options": [
    "Remove it; the files are leftovers",
    "Keep it",
    "Copy the four files to the main checkout's notes first, then remove it"
  ],
  "recommendation": "Remove it, unless sk-ly4 or sk-s40 ring a bell: they were never filed on main.",
  "asked_by": {
    "name": "skills",
    "address": "t75"
  },
  "status": "answered",
  "created": "2026-12-14T00:37:42.534116962Z",
  "answered": "2026-12-14T00:42:09.367852683Z",
  "answer": {
    "pick": [
      "Remove it; the files are leftovers"
    ]
  }
}
---

~/dev/utils/sk-worksync (branch merge/work-fork, already merged into main) predates this coordinator and holds four untracked files: drafts/briefs/sk-worksync.md, drafts/sessions/sk-worksync.md, tickets/sk-ly4.md and tickets/sk-s40.md. Those two ticket ids do not exist on main. Removing the worktree deletes the files.

## Evidence
- "sk-2f2"

## History
- {"at":"2026-12-14T00:42:09.367852683Z","action":{"pick":["Remove it; the files are leftovers"]}}
