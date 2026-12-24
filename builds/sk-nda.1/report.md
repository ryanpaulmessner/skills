# sk-nda.1: tickets skill

Branch `refactor/sk-nda.1-tickets-skill`, reviewed against `8706bd536628df1b4098380d92c62c229132455d`.

- `817b2f2a1e37bae3c9930c107823db5b9755ca54`: unchanged `tickets/sk-nda.3.md` from main, per t75's hook instruction. Compared byte-for-byte.
- `d9663024cff780377990e4ef76077ab84d162dca`: renamed the skill, manifest job, README link, AGENTS pointer and callers. Kept the BEGIN/END FOREMAN markers for the tool that may rewrite them. Replaced the chat-only rule and repeated adoption instructions with repo-based routing. `docket --skill` covers questions, go marks and capacity; `docket stage --help` covers stages absent from that guide. Preserved the Documents and Ticket tool headings, legacy merge config lookup and service prohibition. Updated untracked guidance and its test, not CLI selection.

## Standards

Ready. No findings. The manifest and skill name agree. All 31 adopted skill directories are unchanged against base. No new state or abstractions. `git diff --check` clean. No exclusions.

## Spec

Ready with the exceptions below. No outstanding code fixes. The old skill sent every question to chat. Two fresh interactive `hc run --bg` pi sessions got the same read-only question with the absolute worktree skill path, no tracker commands:

- t129, `/tmp/sk-nda.1.Dw0rPh/a` (`docket.toml` and `tickets/`): “docket ready lists unblocked work—not approval.” Builders ask the coordinator, who “raises them through docket question new and waits for an answer.”
- t12b, sibling `b` (`tickets/` only): “foreman ready (TICKETS=foreman). Ready means unblocked, not approved.” Builders ask the coordinator; “as coordinator, ask the owner in chat and wait for an answer.”

Both reported done. Read their screens, killed and removed both. No control sessions: reference retrieval only. The changed ready-repos test failed against the old adoption string before the fix, then passed. No adopted hits. t75 explicitly approved retaining executable/config/test literals, so the raw grep has more hits than the original wording criterion. Live link application and edits in other repos belong to their owners.

## Risk

The link root matters (`scripts/link.py:11,42–45`). A worktree preview against live links proposes 134 unrelated relinks and two adds, not a prune. Those links target main, where the old skill still exists. Before the edit it proposed 136 relinks. **Do not apply from this worktree.** Level 4 proof: copied the harness link layout into a scratch HOME, rebasing only main skill link targets to this worktree. Ran the actual script and asserted the exact four (operation, name, harness) tuples. Output below. `git grep FOREMAN_SESSION` matches base byte-for-byte under skills. No changes to link.py or check.py.

Coordinator: after merge, dry-run from the permanent checkout and confirm only the two `tickets` adds and two `foreman` removals before applying. Until then the global new path is not live. No publication, ticket closure or live link edits here. Pre-existing untracked `.pi/` untouched. Devserve's opt-in systemd/tmux/Postgres integrations were skipped by default. No other open findings.

## External owner follow-up

Depth-four search of `~/dev`, including hidden/ignored files, excluding linked worktree copies and this repo. These files name the old skill:

- `~/dev/games/wow-addons/AGENTS.md:343`
- `~/dev/games/wow-addons/ui-o-matic/AGENTS.md:608`
- `~/dev/games/wow-addons/we_go_next_dev/AGENTS.md:589`
- `~/dev/music/form-engine/AGENTS.md:55`
- `~/dev/utils/foreman/AGENTS.md:25`

`~/dev/AGENTS.md` points to `~/dev/dotfiles/agents/dev-root/AGENTS.md:33,59`. It mentions the tracker, not a literal skill link. Its owner can add the `tickets` pointer. `~/dev/dotfiles/AGENTS.md:78` also names the fallback tool only.

## Remaining grep hits

- `tickets/SKILL.md:22,24`: fallback executable, service boundary, config paths and explicitly approved legacy adoption only.
- `lessons` and `finishing-a-development-branch`: provenance comments only.
- `devserve` skill, executable, integration test; `dispatch` skill and `test_try_it_brief.py`: `FOREMAN_SESSION` only, deferred to sk-nda.3 by owner decision.
- `dispatch/scripts/ready-repos.py:20`, `test_ready_repos.py:34`: `foreman` executable and stub. `preview-cleanup.py:55–61`: older-host resolver comment and `foreman` resolver/CLI fallback.
- `dispatch/scripts/test_preview_cleanup.py`: `foreman-web.service` fixture, `stub_foreman`, `foreman` stub filename and expected CLI, `WARN_FOREMAN`, `test_legacy_repo_uses_foreman_for_show_even_with_docket_installed`.
- `to-tickets/scripts/publish-demo.py`: `--foreman`, `args.foreman`, `foreman` binary/symlink, `foreman.toml`, `TICKETS=foreman`, `FOREMAN_CONFIG_DIR`, `FOREMAN_URL`, offline `foreman ls/ready/close/check` rehearsal.

## Final gate and dry runs

```text
$ rg -il foreman skills | sort
skills/devserve/scripts/devserve
skills/devserve/scripts/test_integration.py
skills/devserve/SKILL.md
skills/dispatch/scripts/preview-cleanup.py
skills/dispatch/scripts/ready-repos.py
skills/dispatch/scripts/test_preview_cleanup.py
skills/dispatch/scripts/test_ready_repos.py
skills/dispatch/scripts/test_try_it_brief.py
skills/dispatch/SKILL.md
skills/finishing-a-development-branch/SKILL.md
skills/lessons/SKILL.md
skills/tickets/SKILL.md
skills/to-tickets/scripts/publish-demo.py
$ python3 scripts/check.py
68 skills, always-on ~2470/2500 tokens, 0 errors
$ python3 -m unittest discover -s skills/dispatch/scripts
..........................
----------------------------------------------------------------------
Ran 26 tests in 2.041s

OK
$ python3 -m unittest discover -s skills/devserve/scripts
..........sssssssssssssss.sssssssssssssssssss
----------------------------------------------------------------------
Ran 45 tests in 0.008s

OK (skipped=34)
$ docket check (main)
{"valid":true,"errors":[]}
$ HOME=/tmp/sk-nda.1.Dw0rPh/home python3 scripts/link.py
link    /tmp/sk-nda.1.Dw0rPh/home/.claude/skills/tickets -> ~/dev/utils/skills-rename/skills/tickets
unlink  /tmp/sk-nda.1.Dw0rPh/home/.claude/skills/foreman -> ~/dev/utils/skills-rename/skills/foreman
link    /tmp/sk-nda.1.Dw0rPh/home/.agents/skills/tickets -> ~/dev/utils/skills-rename/skills/tickets
unlink  /tmp/sk-nda.1.Dw0rPh/home/.agents/skills/foreman -> ~/dev/utils/skills-rename/skills/foreman
4 actions (dry run; pass --apply)
```

<details><summary>Full live dry run from the worktree (not applied)</summary>

```text
$ python3 scripts/link.py
relink  ~/.claude/skills/analyze-sessions -> ~/dev/utils/skills-rename/skills/analyze-sessions
relink  ~/.claude/skills/animate -> ~/dev/utils/skills-rename/skills/animate
relink  ~/.claude/skills/animation-performance -> ~/dev/utils/skills-rename/skills/animation-performance
relink  ~/.claude/skills/animation-vocabulary -> ~/dev/utils/skills-rename/skills/animation-vocabulary
relink  ~/.claude/skills/apple-design -> ~/dev/utils/skills-rename/skills/apple-design
relink  ~/.claude/skills/ask-sonner -> ~/dev/utils/skills-rename/skills/ask-sonner
relink  ~/.claude/skills/benchmark-checklist -> ~/dev/utils/skills-rename/skills/benchmark-checklist
relink  ~/.claude/skills/break-ui -> ~/dev/utils/skills-rename/skills/break-ui
relink  ~/.claude/skills/code-review -> ~/dev/utils/skills-rename/skills/code-review
relink  ~/.claude/skills/codebase-design -> ~/dev/utils/skills-rename/skills/codebase-design
relink  ~/.claude/skills/correct -> ~/dev/utils/skills-rename/skills/correct
relink  ~/.claude/skills/create-formal-verification-skill -> ~/dev/utils/skills-rename/skills/create-formal-verification-skill
relink  ~/.claude/skills/create-verification-skill -> ~/dev/utils/skills-rename/skills/create-verification-skill
relink  ~/.claude/skills/design-pack -> ~/dev/utils/skills-rename/skills/design-pack
relink  ~/.claude/skills/devserve -> ~/dev/utils/skills-rename/skills/devserve
relink  ~/.claude/skills/diagnosing-bugs -> ~/dev/utils/skills-rename/skills/diagnosing-bugs
relink  ~/.claude/skills/dispatch -> ~/dev/utils/skills-rename/skills/dispatch
relink  ~/.claude/skills/domain-modeling -> ~/dev/utils/skills-rename/skills/domain-modeling
relink  ~/.claude/skills/emil-design-eng -> ~/dev/utils/skills-rename/skills/emil-design-eng
relink  ~/.claude/skills/find-animation-opportunities -> ~/dev/utils/skills-rename/skills/find-animation-opportunities
relink  ~/.claude/skills/finishing-a-development-branch -> ~/dev/utils/skills-rename/skills/finishing-a-development-branch
relink  ~/.claude/skills/flow -> ~/dev/utils/skills-rename/skills/flow
relink  ~/.claude/skills/git-guardrails-claude-code -> ~/dev/utils/skills-rename/skills/git-guardrails-claude-code
relink  ~/.claude/skills/grilling -> ~/dev/utils/skills-rename/skills/grilling
relink  ~/.claude/skills/handoff -> ~/dev/utils/skills-rename/skills/handoff
relink  ~/.claude/skills/implement -> ~/dev/utils/skills-rename/skills/implement
relink  ~/.claude/skills/improve-animations -> ~/dev/utils/skills-rename/skills/improve-animations
relink  ~/.claude/skills/improve-codebase-architecture -> ~/dev/utils/skills-rename/skills/improve-codebase-architecture
relink  ~/.claude/skills/information-architecture -> ~/dev/utils/skills-rename/skills/information-architecture
relink  ~/.claude/skills/lessons -> ~/dev/utils/skills-rename/skills/lessons
relink  ~/.claude/skills/maintain-formal-verification-skill -> ~/dev/utils/skills-rename/skills/maintain-formal-verification-skill
relink  ~/.claude/skills/maintain-verification-skill -> ~/dev/utils/skills-rename/skills/maintain-verification-skill
relink  ~/.claude/skills/migrate-to-shoehorn -> ~/dev/utils/skills-rename/skills/migrate-to-shoehorn
relink  ~/.claude/skills/no-comments -> ~/dev/utils/skills-rename/skills/no-comments
relink  ~/.claude/skills/orient -> ~/dev/utils/skills-rename/skills/orient
relink  ~/.claude/skills/pick-ui-library -> ~/dev/utils/skills-rename/skills/pick-ui-library
relink  ~/.claude/skills/pr -> ~/dev/utils/skills-rename/skills/pr
relink  ~/.claude/skills/principles -> ~/dev/utils/skills-rename/skills/principles
relink  ~/.claude/skills/prototype -> ~/dev/utils/skills-rename/skills/prototype
relink  ~/.claude/skills/research -> ~/dev/utils/skills-rename/skills/research
relink  ~/.claude/skills/retro -> ~/dev/utils/skills-rename/skills/retro
relink  ~/.claude/skills/review-animations -> ~/dev/utils/skills-rename/skills/review-animations
relink  ~/.claude/skills/scaffold-exercises -> ~/dev/utils/skills-rename/skills/scaffold-exercises
relink  ~/.claude/skills/security-audit -> ~/dev/utils/skills-rename/skills/security-audit
relink  ~/.claude/skills/setup-pre-commit -> ~/dev/utils/skills-rename/skills/setup-pre-commit
relink  ~/.claude/skills/show-me -> ~/dev/utils/skills-rename/skills/show-me
relink  ~/.claude/skills/skills-sync -> ~/dev/utils/skills-rename/skills/skills-sync
relink  ~/.claude/skills/statechart -> ~/dev/utils/skills-rename/skills/statechart
relink  ~/.claude/skills/tdd -> ~/dev/utils/skills-rename/skills/tdd
relink  ~/.claude/skills/teach -> ~/dev/utils/skills-rename/skills/teach
link    ~/.claude/skills/tickets -> ~/dev/utils/skills-rename/skills/tickets
relink  ~/.claude/skills/tight-spec -> ~/dev/utils/skills-rename/skills/tight-spec
relink  ~/.claude/skills/to-tickets -> ~/dev/utils/skills-rename/skills/to-tickets
relink  ~/.claude/skills/triage -> ~/dev/utils/skills-rename/skills/triage
relink  ~/.claude/skills/ui-patterns -> ~/dev/utils/skills-rename/skills/ui-patterns
relink  ~/.claude/skills/using-git-worktrees -> ~/dev/utils/skills-rename/skills/using-git-worktrees
relink  ~/.claude/skills/ux-critique -> ~/dev/utils/skills-rename/skills/ux-critique
relink  ~/.claude/skills/ux-laws -> ~/dev/utils/skills-rename/skills/ux-laws
relink  ~/.claude/skills/verify-before-claiming -> ~/dev/utils/skills-rename/skills/verify-before-claiming
relink  ~/.claude/skills/wait-what -> ~/dev/utils/skills-rename/skills/wait-what
relink  ~/.claude/skills/walkthrough -> ~/dev/utils/skills-rename/skills/walkthrough
relink  ~/.claude/skills/wayfinder -> ~/dev/utils/skills-rename/skills/wayfinder
relink  ~/.claude/skills/wizard -> ~/dev/utils/skills-rename/skills/wizard
relink  ~/.claude/skills/writing-beats -> ~/dev/utils/skills-rename/skills/writing-beats
relink  ~/.claude/skills/writing-for-agents -> ~/dev/utils/skills-rename/skills/writing-for-agents
relink  ~/.claude/skills/writing-for-people -> ~/dev/utils/skills-rename/skills/writing-for-people
relink  ~/.claude/skills/writing-fragments -> ~/dev/utils/skills-rename/skills/writing-fragments
relink  ~/.claude/skills/writing-shape -> ~/dev/utils/skills-rename/skills/writing-shape
relink  ~/.agents/skills/analyze-sessions -> ~/dev/utils/skills-rename/skills/analyze-sessions
relink  ~/.agents/skills/animate -> ~/dev/utils/skills-rename/skills/animate
relink  ~/.agents/skills/animation-performance -> ~/dev/utils/skills-rename/skills/animation-performance
relink  ~/.agents/skills/animation-vocabulary -> ~/dev/utils/skills-rename/skills/animation-vocabulary
relink  ~/.agents/skills/apple-design -> ~/dev/utils/skills-rename/skills/apple-design
relink  ~/.agents/skills/ask-sonner -> ~/dev/utils/skills-rename/skills/ask-sonner
relink  ~/.agents/skills/benchmark-checklist -> ~/dev/utils/skills-rename/skills/benchmark-checklist
relink  ~/.agents/skills/break-ui -> ~/dev/utils/skills-rename/skills/break-ui
relink  ~/.agents/skills/code-review -> ~/dev/utils/skills-rename/skills/code-review
relink  ~/.agents/skills/codebase-design -> ~/dev/utils/skills-rename/skills/codebase-design
relink  ~/.agents/skills/correct -> ~/dev/utils/skills-rename/skills/correct
relink  ~/.agents/skills/create-formal-verification-skill -> ~/dev/utils/skills-rename/skills/create-formal-verification-skill
relink  ~/.agents/skills/create-verification-skill -> ~/dev/utils/skills-rename/skills/create-verification-skill
relink  ~/.agents/skills/design-pack -> ~/dev/utils/skills-rename/skills/design-pack
relink  ~/.agents/skills/devserve -> ~/dev/utils/skills-rename/skills/devserve
relink  ~/.agents/skills/diagnosing-bugs -> ~/dev/utils/skills-rename/skills/diagnosing-bugs
relink  ~/.agents/skills/dispatch -> ~/dev/utils/skills-rename/skills/dispatch
relink  ~/.agents/skills/domain-modeling -> ~/dev/utils/skills-rename/skills/domain-modeling
relink  ~/.agents/skills/emil-design-eng -> ~/dev/utils/skills-rename/skills/emil-design-eng
relink  ~/.agents/skills/find-animation-opportunities -> ~/dev/utils/skills-rename/skills/find-animation-opportunities
relink  ~/.agents/skills/finishing-a-development-branch -> ~/dev/utils/skills-rename/skills/finishing-a-development-branch
relink  ~/.agents/skills/flow -> ~/dev/utils/skills-rename/skills/flow
relink  ~/.agents/skills/git-guardrails-claude-code -> ~/dev/utils/skills-rename/skills/git-guardrails-claude-code
relink  ~/.agents/skills/grilling -> ~/dev/utils/skills-rename/skills/grilling
relink  ~/.agents/skills/handoff -> ~/dev/utils/skills-rename/skills/handoff
relink  ~/.agents/skills/implement -> ~/dev/utils/skills-rename/skills/implement
relink  ~/.agents/skills/improve-animations -> ~/dev/utils/skills-rename/skills/improve-animations
relink  ~/.agents/skills/improve-codebase-architecture -> ~/dev/utils/skills-rename/skills/improve-codebase-architecture
relink  ~/.agents/skills/information-architecture -> ~/dev/utils/skills-rename/skills/information-architecture
relink  ~/.agents/skills/lessons -> ~/dev/utils/skills-rename/skills/lessons
relink  ~/.agents/skills/maintain-formal-verification-skill -> ~/dev/utils/skills-rename/skills/maintain-formal-verification-skill
relink  ~/.agents/skills/maintain-verification-skill -> ~/dev/utils/skills-rename/skills/maintain-verification-skill
relink  ~/.agents/skills/migrate-to-shoehorn -> ~/dev/utils/skills-rename/skills/migrate-to-shoehorn
relink  ~/.agents/skills/no-comments -> ~/dev/utils/skills-rename/skills/no-comments
relink  ~/.agents/skills/orient -> ~/dev/utils/skills-rename/skills/orient
relink  ~/.agents/skills/pick-ui-library -> ~/dev/utils/skills-rename/skills/pick-ui-library
relink  ~/.agents/skills/pr -> ~/dev/utils/skills-rename/skills/pr
relink  ~/.agents/skills/principles -> ~/dev/utils/skills-rename/skills/principles
relink  ~/.agents/skills/prototype -> ~/dev/utils/skills-rename/skills/prototype
relink  ~/.agents/skills/research -> ~/dev/utils/skills-rename/skills/research
relink  ~/.agents/skills/retro -> ~/dev/utils/skills-rename/skills/retro
relink  ~/.agents/skills/review-animations -> ~/dev/utils/skills-rename/skills/review-animations
relink  ~/.agents/skills/scaffold-exercises -> ~/dev/utils/skills-rename/skills/scaffold-exercises
relink  ~/.agents/skills/security-audit -> ~/dev/utils/skills-rename/skills/security-audit
relink  ~/.agents/skills/setup-pre-commit -> ~/dev/utils/skills-rename/skills/setup-pre-commit
relink  ~/.agents/skills/show-me -> ~/dev/utils/skills-rename/skills/show-me
relink  ~/.agents/skills/skills-sync -> ~/dev/utils/skills-rename/skills/skills-sync
relink  ~/.agents/skills/statechart -> ~/dev/utils/skills-rename/skills/statechart
relink  ~/.agents/skills/tdd -> ~/dev/utils/skills-rename/skills/tdd
relink  ~/.agents/skills/teach -> ~/dev/utils/skills-rename/skills/teach
link    ~/.agents/skills/tickets -> ~/dev/utils/skills-rename/skills/tickets
relink  ~/.agents/skills/tight-spec -> ~/dev/utils/skills-rename/skills/tight-spec
relink  ~/.agents/skills/to-tickets -> ~/dev/utils/skills-rename/skills/to-tickets
relink  ~/.agents/skills/triage -> ~/dev/utils/skills-rename/skills/triage
relink  ~/.agents/skills/ui-patterns -> ~/dev/utils/skills-rename/skills/ui-patterns
relink  ~/.agents/skills/using-git-worktrees -> ~/dev/utils/skills-rename/skills/using-git-worktrees
relink  ~/.agents/skills/ux-critique -> ~/dev/utils/skills-rename/skills/ux-critique
relink  ~/.agents/skills/ux-laws -> ~/dev/utils/skills-rename/skills/ux-laws
relink  ~/.agents/skills/verify-before-claiming -> ~/dev/utils/skills-rename/skills/verify-before-claiming
relink  ~/.agents/skills/wait-what -> ~/dev/utils/skills-rename/skills/wait-what
relink  ~/.agents/skills/walkthrough -> ~/dev/utils/skills-rename/skills/walkthrough
relink  ~/.agents/skills/wayfinder -> ~/dev/utils/skills-rename/skills/wayfinder
relink  ~/.agents/skills/wizard -> ~/dev/utils/skills-rename/skills/wizard
relink  ~/.agents/skills/writing-beats -> ~/dev/utils/skills-rename/skills/writing-beats
relink  ~/.agents/skills/writing-for-agents -> ~/dev/utils/skills-rename/skills/writing-for-agents
relink  ~/.agents/skills/writing-for-people -> ~/dev/utils/skills-rename/skills/writing-for-people
relink  ~/.agents/skills/writing-fragments -> ~/dev/utils/skills-rename/skills/writing-fragments
relink  ~/.agents/skills/writing-shape -> ~/dev/utils/skills-rename/skills/writing-shape
136 actions (dry run; pass --apply)
```

</details>
