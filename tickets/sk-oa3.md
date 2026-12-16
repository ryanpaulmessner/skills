---
id: sk-oa3
title: "A plugin installed mid-session blocks every open coordinator on a dialog until a person answers"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Owner chose (sk-q-29d2348ae9b0e020) to close with the rule for agents, no live reproduction. Cause: Claude Code 2.1.337 offers a plugin installed elsewhere to every open session; rust-analyzer-lsp was installed at user scope; no setting suppresses the dialog (builds/sk-oa3/report.md). No skill here installs plugins, so the fix (a guard refusing agent-run plugin installs plus one AGENTS.md line) was handed to the dotfiles coordinator t16s. Not verified live."
---

## Incident
2026-12-14: after the plugin rust-analyzer-lsp@claude-plugins-official was installed, each open Claude Code session showed 'Turn on the plugin …? It was installed while this session was open' (Not now / Turn it on / Chat about this). The gw2 (t1cb), we_go_next_dev (t1bn) and form-engine (t8r) coordinators are still blocked on it hours later; docket reports all three as unreachable ('The coordinator cannot receive notices'), so their notices and build reports go nowhere. The skills and dotfiles coordinators were stalled by the same thing until the owner answered. Agents may not answer another session's dialog (hc send --force is banned for this reason).

## Build
- Find the cause first: which Claude Code setting or install path produces this dialog, and whether a setting suppresses it or defers it to the next start (use the claude-code-guide docs; probe in a scratch session, never in a coordinator).
- Then the smallest fix: a setting in the dotfiles-managed Claude config (that part is a dotfiles ticket for its coordinator), and/or a line in the skills that install plugins or tools saying when it is safe to install.
- Coordinators already notice a blocked peer only by accident; say in the report whether go-state.py or orient should list coordinators blocked on a dialog (docket already reports them unreachable).

## Acceptance
- [ ] Cause and the available settings written up with evidence from a scratch session
- [ ] The chosen fix shown to work: installing a plugin with sessions open no longer blocks them, or the rule that prevents it is in the right skill

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: 2026-12-14, owner (step sk-s-24296b5280022d03): the gw2, we_go_next_dev and form-engine coordinators are left on the dialog on purpose; he does not want those repos to move forward. He asked for a 'parked' state on an entire project until he is ready to work on it again, so it does not show in the top bar. That feature is docket's (passed to its coordinator t1fx). This ticket keeps only the cause and fix of the mid-session plugin dialog; the three terminals are not a fault to chase.
- 2026-12-14 user: Dotfiles ticket for the guard and AGENTS.md line: dot-w76 (needs the owner's Go there).
- 2026-12-14 user: dot-w76 merged and live (dotfiles pull request 79): the Claude Code shell guard refuses agent-run claude plugin install/enable/disable/update/uninstall/init/prune and marketplace add/remove/update.
