---
id: sk-nda.4
title: "dispatch: merge approval comes from the Pull requests screen, not a filed question"
type: task
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 33. Fresh sessions: old text 5/5 proposed a merge question, new text 5/5 sent the link and waited. Try it section added to the pr template. The Approve button and hook were not exercised; docket's own guide text is the docket coordinator's fix."
---

## Context
Reported 2026-12-13 by the form-engine coordinator through the docket coordinator, at the owner's request: it filed a confirm question for each of six pull requests, because dispatch Close out step 6 ('a confirm question with the PR URL as evidence') and the tickets skill's Boundaries line read as an instruction to create one. The owner approves on docket's Pull requests screen; its Approve button records the answer itself and satisfies the merge-approval hook. The docket coordinator is fixing docket's help text on its side.

## Change
- dispatch Close out step 6: after opening the pull request, stop. It appears on the Pull requests screen. The approval arrives as the notice '[docket question <id>] answered accept'. Before 'gh pr merge', verify with 'docket question show <id> --json': answer is accept and the pull URL is this pull request. Never run 'docket question new --pull' for a merge.
- Same correction wherever else the old wording lives (tickets skill Boundaries, flow, the Wake-ups table row if it implies filing).
- Try-it steps go in the pull request body, so the owner reads them where he approves: add a slot to the pr skill's template (pr is an adapted skill; record the edit in its provenance comment) and point dispatch step 5 at it.

## Acceptance
- [ ] rg for 'confirm question' and 'question new' across skills shows no text that tells a coordinator to file a question for a merge; output in the report
- [ ] The pr template has a Try it slot, used only when the change is something the owner can run, with what to run and what he should see
- [ ] Fresh-session check (writing-for-agents method): given the new dispatch text and an opened pull request, 5 of 5 sessions stop and wait rather than file a question; a control with the old text shows the failure
- [ ] python3 scripts/check.py and the dispatch script tests pass

## Notes
- 2026-12-13 user: Build reported the pi guard refuses 'hc rm <address>' as a bare file deletion (false positive). Told it not to work around the guard: it kills its test sessions and lists them; the coordinator removes them at close-out. Exact command and refusal text to come in the report, then report to the hooks' owner (dotfiles).
