---
id: sk-77y
title: "Design changes skip the owner: no design pass shown before the build, no screenshots in the pull request -> launch and publish refuse without them"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 80 at head 008f201: brief Design section, launch refusals, publish refusal without embedded captures, prepare --self --design, stop rule for builds, planning and pr skill text. 208 tests; fresh sessions 5 of 5 on both scenarios. The end-to-end proof with a real visual change is carried to sk-1el."
---

Owner direction, 2026-12-14, verbatim (via docket coordinator t1fx): 'we need to engineer into our process/harness that design revisions need to complete a design pass and present it to the owner and that any design changes that need to be merged should present screenshots'.

Cause: two docket window changes were built from an agent-written critique with no mockup shown to him; a colour sweep was disclosed only under Not verified in a pull request. Docket side: docket-86l (a recorded design approval gates dispatch; captures required on the card) and docket-1ob (pull request cards show the images). A prose rule already existed (pr skill: screenshots required for anything the user sees) and did not stop it, so the output must be checks.

check: better API, skills/dispatch/scripts/launch.py and closeout.py
blocks: launch.py start for a brief that changes what a user sees with no recorded owner answer on images; closeout.py publish for such a build whose pr.md has no embedded capture under Evidence, or mentions the visual change only under Not verified
passes: a brief whose design section says 'None: nothing a user sees changes' launches and publishes as today

Build (one epic's worth; split into children at planning):
1. Brief template + launch.py: a required '## Design' section. Either 'None: nothing a user sees changes (window, page, terminal layout, theme, copy)', or the id of a docket question answered by the owner whose evidence includes the design-pack images he saw. launch.py start verifies the id is answered accept (or a chosen option) and refuses otherwise. Coordinate the record shape with docket-86l so the two gates read the same approval.
2. closeout.py publish: when the Design section is not None, pr.md must embed at least one image under Evidence and name the visual change in the title and Summary; a visual change described only under Not verified is refused. Captures per the pr skill (pr-assets branch).
3. Skills text, minimal: flow / to-tickets / implement route any change to what a user sees through design-pack and an owner answer on images before tickets are marked buildable; dispatch names the Design section; pr skill: a visual change beyond the title belongs in the title and Summary with captures, never only under Not verified. Fresh-session tests before/after for each text change.
4. A build that discovers mid-way that it must change what a user sees stops and asks the coordinator (brief Standing rules), who gets the owner's answer on images before work continues.

Acceptance: tests with fakes for both refusals and the pass case; one real user-visible change taken through the whole path with the owner answering on images and the pull request showing them.

build state: filed

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
