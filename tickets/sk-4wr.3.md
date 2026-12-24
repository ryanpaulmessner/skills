---
id: sk-4wr.3
title: "Give each role its own guards and stop condition"
type: feature
status: closed
priority: 2
parent: sk-4wr
blocked_by: ["sk-4wr.1","sk-4wr.2"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 128 merged: house-guard runs recorded-asks.py and stalled-go.py at pi turn end (agent_before_settle), continues once on a block, reports a hook that cannot run; tests are isolated from the caller Herdr identity. Role command limits are live in dotfiles (pull request 93). A role-labelled pi session is first tried in sk-4wr.8."
---

## For you
The coordinator loop is held to stalled-Go; the chat session is held to recorded asks and saved instructions, and never to finishing builds.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
The role check shared by stalled-go and recorded-asks (identity from the live Herdr role label plus main checkout, never the folder alone); the writer table as refusals; the same rules in pi house-guard. Hook edits are requested from the dotfiles coordinator.

## Leaves alone
Owner and merge-approval guards: they stay on every role.

## How to check
Tests per hook: chat is not blocked by a stalled Go ticket; the coordinator is; a session with a missing or conflicting role may read and is refused role writes.

## Risk or cost
Medium. A wrong role check could silence the stalled-Go hook; missing identity must fail closed for writes.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Blocked on sk-4wr.2 (coordinator filing mistake corrected 2026-12-16): the guards tell roles apart by the Herdr role label and main checkout that sk-4wr.2 defines. The hook files live in the dotfiles repo, so the hook changes are requested from the dotfiles coordinator as a dotfiles ticket; this ticket keeps the pi house-guard side and the tests here.
- 2026-12-16 user: Hook side is dotfiles ticket dot-wpb (filed 2026-12-16, waits for sk-4wr.2 and the owner Go there). Coordinator decisions given to the dotfiles coordinator, narrower than plan section 3 so ordinary sessions keep working: unlabelled sessions get no new refusals; role=owner-chat and conflicting identity are refused the coordinator-only commands (launch.py prepare/fill/start/round/design; closeout.py publish/retire/records/install; hc run; hc send/keys/kill/rm to a ticket-labelled terminal; docket hold/release/step create/close/update --status; git push; gh pr create/merge/edit); HC_TERMINAL_ID unset keeps the checkout-only fallback; set but unreadable is unknown identity (no folder fallback, turn-end checks report and allow, coordinator-only commands refused).
- 2026-12-16 user: From the dotfiles coordinator 2026-12-16: dot-wpb is dotfiles pull request 93 (stacked on 92, dot-frv), awaiting the owner. What it does: (1) pi gets the coordinator-only command limits through the shared shell script; pi has no Stop hooks, so turn-end checks exist in Claude Code only. (2) A role-labelled session whose hook cwd is not its main checkout, or with a second live local holder of the same role and checkout, is a conflict: Stop checks skipped with a notice, listed commands refused. (3) A Herdr-visible session with no role label gets no turn-end reminders even in a main checkout; HC_TERMINAL_ID unset keeps the folder rule. (4) hc get timeout 2 s; on failure the listed commands are refused for any session; hc send to a readable non-ticket terminal still passes. Not verified there: a live pair. So what is left for this ticket after 93 merges: turn-end checks for a pi coordinator or pi chat session (house-guard has no turn-end event today), and the house-guard tests for the role limits.
