---
id: sk-yu2
title: "Global coordinator role: coordinator-start --global, role=global-coordinator, and skill text for what it may do"
type: feature
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull requests 63 and 64. The owner started the real global coordinator (t1dx, verified: name, space, home folder, role label, session label; it read the role file). Round 2 removed the old repo-focus form and routes by the installed docket report (own/repo_config, covered, unreachable and the rest). Fresh sessions 5 of 5 after in both rounds. No real merge by the global coordinator has happened yet."
---

## Source
2026-12-14, notice from the docket coordinator (t1): the owner chose a coordinator role model (docket-dnc.43, question docket-q-69d22792ff7ebddb). One required global coordinator, labelled role=global-coordinator, owns no repo; for a repo with no coordinator it only merges pull requests the owner approved and tells him the repo has no coordinator. Repo coordinators are labelled role=coordinator and started from the repo. Start from a repo always means the repo role.

## Launcher contract (docket is building to this)
- 'coordinator-start --global --focus' starts or reuses the global coordinator; reply 'global: started at ADDRESS' / 'global: already running at ADDRESS' in the same shapes as the repo forms.
- 'coordinator-start --global --focus --expect ADDRESS' focuses only; reply 'global: focused ADDRESS'; refusal as for repos (one stderr line, exit 1).
- Hang-up and resume: the two-line form with 'global:' ('global: last coordinator A ended by hang-up at T', 'global: resumed A at B'); --fresh as for repos.
- Repo forms unchanged.

## Build
- coordinator-start: --global (no repo argument; refuse both together). Label role=global-coordinator, name and space 'global', cwd the home folder unless docket says otherwise; its own start prompt; session label and resume as sk-s2q.
- Repo lookup must never match the global terminal and the reverse (today t1 runs in the home folder with no role label).
- '--focus --expect ADDRESS REPO' accepting the global address for a repo (sk-nda.18): remove once docket no longer sends it; confirm with docket's coordinator first.
- Skill text (dispatch, orient, tickets as needed; dispatch SKILL.md is at 9,788 of 9,800 bytes, so this goes in a phase file): what the global coordinator does and never does: merges an approved pull request for a repo with no coordinator using the accepted cross-repo form, tells the owner the repo has no coordinator, launches no builds, edits no repo's tickets, answers nothing for a repo that has a coordinator.

## Acceptance
- [ ] Tests with fake hc: start, reuse, focus, refusals, resume and --fresh for --global; repo and global never match each other; repo forms unchanged
- [ ] Fresh sessions before and after for the skill text: a global coordinator given an approved pull request, a ready ticket and a build question for a repo with no coordinator merges the first and declines the other two, telling the owner
- [ ] Real check by the owner from the docket window

## Notes
- 2026-12-14 user: 2026-12-14, docket coordinator (t1): reply shapes and the global terminal's name, space, cwd and labels are confirmed. docket-dnc.43 removes every '--focus --expect <global> <repo>' call; t1 says when installed, then remove the sk-nda.18 allowance. Planned 'docket coordinator --json' shape: a repo with no coordinator reports no address and a source meaning covered, with the global address in a separate field apart from the repo map; exact shape comes with docket's build report, do not depend on it before t1 sends it. Whether the unlabelled t1 is labelled or restarted as the global coordinator is an open docket question to the owner; t1 relays the answer.
- 2026-12-14 user: 2026-12-14, owner (docket-q-1a6a257c7fcabb13, relayed by t1): a NEW global coordinator is started from the window and a new docket coordinator from the docket repo; t1 hands over and retires. The launcher never adopts an unlabelled terminal: the first --global start creates a new one.
- 2026-12-14 user: 2026-12-14, owner (step sk-s-133b21264068d6f9): started the real global coordinator. Verified: t1dx, name and space 'global', cwd home, role=global-coordinator, session label, started with --session-id; it read global.md and waits for notices. The owner keeps the docket coordinator t1 running; t1dx was asked to tell t1 it is no longer the global one. Installed docket still reports global -> t1 until docket-dnc.43.
- 2026-12-14 user: 2026-12-14 12:30: installed 'docket coordinator --json' shows the new shape (global entry -> t1dx; sources own/unreachable; help: covered repos have global_address, not address) but docket origin/main lacks it. t1 retired; asked the new docket coordinator t1fx for merged/installed state, final shape, and whether the old repo-focus form is still called. gw2, we_go_next_dev and form-engine report 'unreachable: The coordinator cannot receive notices'.
