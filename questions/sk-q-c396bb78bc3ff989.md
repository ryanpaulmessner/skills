---
{
  "id": "sk-q-c396bb78bc3ff989",
  "ticket": "sk-9ro.3",
  "title": "We Go Next dock fix is ready: how should it be published?",
  "kind": "choice",
  "options": [
    "I push We Go Next main myself first ('git push origin main' in we_go_next_dev); then you open the pull request and I approve it",
    "Open the pull request now against remote main; I accept that it shows all 60 commits",
    "No pull request: fast-forward We Go Next's local main to f9d811b, push nothing (as was done for the devserve config commit)"
  ],
  "recommendation": "The first, if those 59 commits are ready to be on the remote; otherwise the third. Either way I then take the preview down, which completes sk-9ro.3.",
  "asked_by": {
    "name": "skills",
    "address": "t75"
  },
  "status": "answered",
  "created": "2026-12-14T00:53:24.730349109Z",
  "answered": "2026-12-14T00:54:24.396969794Z",
  "answer": {
    "write": "I just pushed main"
  }
}
---

The build found the page was right and the two tests were racing it: the dock and follow-up context are removed about 4 to 12 ms after the click, and the tests checked once, immediately. The fix is two lines in test page objects (wait until none remain); no app change. Commit f9d811b on branch fix/we-e1m-analysis-dock-tests. I reran the two feature tests: 4 tests, 0 failures; the build's full run: 633 tests and 7 features, 0 failures, mix quality clean. To see the page itself: http://127.0.0.1:4120/encounters/entry-1?tab=damage, Show analysis panel, pick 'Why did this pull wipe?', Death Recap, Close panel: the panel should disappear and Death Recap stay selected. Do not press the blue Ask button. The snag: We Go Next's local main is 59 commits ahead of its remote, and the fixed files do not exist on the remote's main, so a pull request cannot be based there until main is pushed.

## Evidence
- "sk-9ro.3"
- "builds/sk-9ro.3/report.md"

## History
- {"at":"2026-12-14T00:54:24.396969794Z","action":{"write":"I just pushed main"}}
