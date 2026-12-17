---
id: sk-nda.7
title: "Filed a docket question to merge a pull request in a repo outside docket's config -> never a question for a pull request, in any repo"
type: chore
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 39: dispatch says never a question for a pull request, in any repo; a repo outside docket's config is approved in chat or added to the config. No fresh-session test of the wording. Stronger check is docket-u03 in the docket repo."
---

## Incident (2026-12-13)
The coordinator opened GW2 pull request 1 (rpmessner/GW2AccountInfo). GW2 is not in docket's config, so the pull request does not show on the owner's Pull requests tab. On another coordinator's advice it filed 'Merge GW2 pull request 1?' as a confirm question with the URL as evidence. Owner's answer: 'there's a whole separate tab for pull requests, you shouldn't be asking questions for pull requests, fix our skills so you know to do this'.

What made the wrong move look right: dispatch Close out step 6 says never file a merge question and that chat approval counts where the merge-approval rule is off, but it does not say what to do when the repo is outside docket's config; a peer coordinator suggested the question; and the new Owner asks rule ('record every ask') seemed to require a record. The prose rule existed and was overridden: a repeat of sk-nda.4.

## Proposal
check: better API, in docket (its coordinator's repo): 'docket question new' refuses when the title, ask or evidence is a GitHub pull request URL and the question asks to merge or approve it, with the message 'pull requests are approved on the Pull requests tab; for a repo not listed there, add it to docket config or approve in chat'.
blocks: docket question new --ticket sk-9ro.7 --kind confirm --title 'Merge GW2 pull request 1?' --evidence https://github.com/rpmessner/GW2AccountInfo/pull/1
passes: docket question new --ticket sk-9ro.3 --kind choice --title 'How should the fix be published?' (a choice about publication, not a merge approval)

## Skill text (this repo)
dispatch Close out step 6: the never-a-question rule holds in every repo and whoever advises otherwise. A repo outside docket's config does not appear on the Pull requests tab: say so in the one line that carries the link; Ryan approves that pull request in chat, or adds the repo to docket's config. Owner asks already excepts merge approval; make the exception say 'in any repo'.

## Acceptance
- [ ] dispatch states it; python3 scripts/check.py passes
- [ ] Check request sent to the docket coordinator, id noted here
Build state: skill text built by the coordinator on docs/<this id>-...; docket check filed with its coordinator

## Notes
- 2026-12-13 user: Docket-side check filed by its coordinator: docket-u03 (refuse merge or approve questions for a pull request; planted and must-pass cases included); needs the owner's Go there. The docket coordinator is asking the owner whether GW2 and we_go_next_dev go on the Pull requests tab.
- 2026-12-13 user: Docket coordinator: notice-noise kinks are docket-pbu; two-ticket label is docket-kaw.
