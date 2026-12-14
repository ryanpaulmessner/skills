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
link    /tmp/sk-nda.1.Dw0rPh/home/.claude/skills/tickets -> /home/rpmessner/dev/utils/skills-rename/skills/tickets
unlink  /tmp/sk-nda.1.Dw0rPh/home/.claude/skills/foreman -> /home/rpmessner/dev/utils/skills-rename/skills/foreman
link    /tmp/sk-nda.1.Dw0rPh/home/.agents/skills/tickets -> /home/rpmessner/dev/utils/skills-rename/skills/tickets
unlink  /tmp/sk-nda.1.Dw0rPh/home/.agents/skills/foreman -> /home/rpmessner/dev/utils/skills-rename/skills/foreman
4 actions (dry run; pass --apply)
```

<details><summary>Full live dry run from the worktree (not applied)</summary>

```text
$ python3 scripts/link.py
relink  /home/rpmessner/.claude/skills/analyze-sessions -> /home/rpmessner/dev/utils/skills-rename/skills/analyze-sessions
relink  /home/rpmessner/.claude/skills/animate -> /home/rpmessner/dev/utils/skills-rename/skills/animate
relink  /home/rpmessner/.claude/skills/animation-performance -> /home/rpmessner/dev/utils/skills-rename/skills/animation-performance
relink  /home/rpmessner/.claude/skills/animation-vocabulary -> /home/rpmessner/dev/utils/skills-rename/skills/animation-vocabulary
relink  /home/rpmessner/.claude/skills/apple-design -> /home/rpmessner/dev/utils/skills-rename/skills/apple-design
relink  /home/rpmessner/.claude/skills/ask-sonner -> /home/rpmessner/dev/utils/skills-rename/skills/ask-sonner
relink  /home/rpmessner/.claude/skills/benchmark-checklist -> /home/rpmessner/dev/utils/skills-rename/skills/benchmark-checklist
relink  /home/rpmessner/.claude/skills/break-ui -> /home/rpmessner/dev/utils/skills-rename/skills/break-ui
relink  /home/rpmessner/.claude/skills/code-review -> /home/rpmessner/dev/utils/skills-rename/skills/code-review
relink  /home/rpmessner/.claude/skills/codebase-design -> /home/rpmessner/dev/utils/skills-rename/skills/codebase-design
relink  /home/rpmessner/.claude/skills/correct -> /home/rpmessner/dev/utils/skills-rename/skills/correct
relink  /home/rpmessner/.claude/skills/create-formal-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/create-formal-verification-skill
relink  /home/rpmessner/.claude/skills/create-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/create-verification-skill
relink  /home/rpmessner/.claude/skills/design-pack -> /home/rpmessner/dev/utils/skills-rename/skills/design-pack
relink  /home/rpmessner/.claude/skills/devserve -> /home/rpmessner/dev/utils/skills-rename/skills/devserve
relink  /home/rpmessner/.claude/skills/diagnosing-bugs -> /home/rpmessner/dev/utils/skills-rename/skills/diagnosing-bugs
relink  /home/rpmessner/.claude/skills/dispatch -> /home/rpmessner/dev/utils/skills-rename/skills/dispatch
relink  /home/rpmessner/.claude/skills/domain-modeling -> /home/rpmessner/dev/utils/skills-rename/skills/domain-modeling
relink  /home/rpmessner/.claude/skills/emil-design-eng -> /home/rpmessner/dev/utils/skills-rename/skills/emil-design-eng
relink  /home/rpmessner/.claude/skills/find-animation-opportunities -> /home/rpmessner/dev/utils/skills-rename/skills/find-animation-opportunities
relink  /home/rpmessner/.claude/skills/finishing-a-development-branch -> /home/rpmessner/dev/utils/skills-rename/skills/finishing-a-development-branch
relink  /home/rpmessner/.claude/skills/flow -> /home/rpmessner/dev/utils/skills-rename/skills/flow
relink  /home/rpmessner/.claude/skills/git-guardrails-claude-code -> /home/rpmessner/dev/utils/skills-rename/skills/git-guardrails-claude-code
relink  /home/rpmessner/.claude/skills/grilling -> /home/rpmessner/dev/utils/skills-rename/skills/grilling
relink  /home/rpmessner/.claude/skills/handoff -> /home/rpmessner/dev/utils/skills-rename/skills/handoff
relink  /home/rpmessner/.claude/skills/implement -> /home/rpmessner/dev/utils/skills-rename/skills/implement
relink  /home/rpmessner/.claude/skills/improve-animations -> /home/rpmessner/dev/utils/skills-rename/skills/improve-animations
relink  /home/rpmessner/.claude/skills/improve-codebase-architecture -> /home/rpmessner/dev/utils/skills-rename/skills/improve-codebase-architecture
relink  /home/rpmessner/.claude/skills/information-architecture -> /home/rpmessner/dev/utils/skills-rename/skills/information-architecture
relink  /home/rpmessner/.claude/skills/lessons -> /home/rpmessner/dev/utils/skills-rename/skills/lessons
relink  /home/rpmessner/.claude/skills/maintain-formal-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/maintain-formal-verification-skill
relink  /home/rpmessner/.claude/skills/maintain-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/maintain-verification-skill
relink  /home/rpmessner/.claude/skills/migrate-to-shoehorn -> /home/rpmessner/dev/utils/skills-rename/skills/migrate-to-shoehorn
relink  /home/rpmessner/.claude/skills/no-comments -> /home/rpmessner/dev/utils/skills-rename/skills/no-comments
relink  /home/rpmessner/.claude/skills/orient -> /home/rpmessner/dev/utils/skills-rename/skills/orient
relink  /home/rpmessner/.claude/skills/pick-ui-library -> /home/rpmessner/dev/utils/skills-rename/skills/pick-ui-library
relink  /home/rpmessner/.claude/skills/pr -> /home/rpmessner/dev/utils/skills-rename/skills/pr
relink  /home/rpmessner/.claude/skills/principles -> /home/rpmessner/dev/utils/skills-rename/skills/principles
relink  /home/rpmessner/.claude/skills/prototype -> /home/rpmessner/dev/utils/skills-rename/skills/prototype
relink  /home/rpmessner/.claude/skills/research -> /home/rpmessner/dev/utils/skills-rename/skills/research
relink  /home/rpmessner/.claude/skills/retro -> /home/rpmessner/dev/utils/skills-rename/skills/retro
relink  /home/rpmessner/.claude/skills/review-animations -> /home/rpmessner/dev/utils/skills-rename/skills/review-animations
relink  /home/rpmessner/.claude/skills/scaffold-exercises -> /home/rpmessner/dev/utils/skills-rename/skills/scaffold-exercises
relink  /home/rpmessner/.claude/skills/security-audit -> /home/rpmessner/dev/utils/skills-rename/skills/security-audit
relink  /home/rpmessner/.claude/skills/setup-pre-commit -> /home/rpmessner/dev/utils/skills-rename/skills/setup-pre-commit
relink  /home/rpmessner/.claude/skills/show-me -> /home/rpmessner/dev/utils/skills-rename/skills/show-me
relink  /home/rpmessner/.claude/skills/skills-sync -> /home/rpmessner/dev/utils/skills-rename/skills/skills-sync
relink  /home/rpmessner/.claude/skills/statechart -> /home/rpmessner/dev/utils/skills-rename/skills/statechart
relink  /home/rpmessner/.claude/skills/tdd -> /home/rpmessner/dev/utils/skills-rename/skills/tdd
relink  /home/rpmessner/.claude/skills/teach -> /home/rpmessner/dev/utils/skills-rename/skills/teach
link    /home/rpmessner/.claude/skills/tickets -> /home/rpmessner/dev/utils/skills-rename/skills/tickets
relink  /home/rpmessner/.claude/skills/tight-spec -> /home/rpmessner/dev/utils/skills-rename/skills/tight-spec
relink  /home/rpmessner/.claude/skills/to-tickets -> /home/rpmessner/dev/utils/skills-rename/skills/to-tickets
relink  /home/rpmessner/.claude/skills/triage -> /home/rpmessner/dev/utils/skills-rename/skills/triage
relink  /home/rpmessner/.claude/skills/ui-patterns -> /home/rpmessner/dev/utils/skills-rename/skills/ui-patterns
relink  /home/rpmessner/.claude/skills/using-git-worktrees -> /home/rpmessner/dev/utils/skills-rename/skills/using-git-worktrees
relink  /home/rpmessner/.claude/skills/ux-critique -> /home/rpmessner/dev/utils/skills-rename/skills/ux-critique
relink  /home/rpmessner/.claude/skills/ux-laws -> /home/rpmessner/dev/utils/skills-rename/skills/ux-laws
relink  /home/rpmessner/.claude/skills/verify-before-claiming -> /home/rpmessner/dev/utils/skills-rename/skills/verify-before-claiming
relink  /home/rpmessner/.claude/skills/wait-what -> /home/rpmessner/dev/utils/skills-rename/skills/wait-what
relink  /home/rpmessner/.claude/skills/walkthrough -> /home/rpmessner/dev/utils/skills-rename/skills/walkthrough
relink  /home/rpmessner/.claude/skills/wayfinder -> /home/rpmessner/dev/utils/skills-rename/skills/wayfinder
relink  /home/rpmessner/.claude/skills/wizard -> /home/rpmessner/dev/utils/skills-rename/skills/wizard
relink  /home/rpmessner/.claude/skills/writing-beats -> /home/rpmessner/dev/utils/skills-rename/skills/writing-beats
relink  /home/rpmessner/.claude/skills/writing-for-agents -> /home/rpmessner/dev/utils/skills-rename/skills/writing-for-agents
relink  /home/rpmessner/.claude/skills/writing-for-people -> /home/rpmessner/dev/utils/skills-rename/skills/writing-for-people
relink  /home/rpmessner/.claude/skills/writing-fragments -> /home/rpmessner/dev/utils/skills-rename/skills/writing-fragments
relink  /home/rpmessner/.claude/skills/writing-shape -> /home/rpmessner/dev/utils/skills-rename/skills/writing-shape
relink  /home/rpmessner/.agents/skills/analyze-sessions -> /home/rpmessner/dev/utils/skills-rename/skills/analyze-sessions
relink  /home/rpmessner/.agents/skills/animate -> /home/rpmessner/dev/utils/skills-rename/skills/animate
relink  /home/rpmessner/.agents/skills/animation-performance -> /home/rpmessner/dev/utils/skills-rename/skills/animation-performance
relink  /home/rpmessner/.agents/skills/animation-vocabulary -> /home/rpmessner/dev/utils/skills-rename/skills/animation-vocabulary
relink  /home/rpmessner/.agents/skills/apple-design -> /home/rpmessner/dev/utils/skills-rename/skills/apple-design
relink  /home/rpmessner/.agents/skills/ask-sonner -> /home/rpmessner/dev/utils/skills-rename/skills/ask-sonner
relink  /home/rpmessner/.agents/skills/benchmark-checklist -> /home/rpmessner/dev/utils/skills-rename/skills/benchmark-checklist
relink  /home/rpmessner/.agents/skills/break-ui -> /home/rpmessner/dev/utils/skills-rename/skills/break-ui
relink  /home/rpmessner/.agents/skills/code-review -> /home/rpmessner/dev/utils/skills-rename/skills/code-review
relink  /home/rpmessner/.agents/skills/codebase-design -> /home/rpmessner/dev/utils/skills-rename/skills/codebase-design
relink  /home/rpmessner/.agents/skills/correct -> /home/rpmessner/dev/utils/skills-rename/skills/correct
relink  /home/rpmessner/.agents/skills/create-formal-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/create-formal-verification-skill
relink  /home/rpmessner/.agents/skills/create-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/create-verification-skill
relink  /home/rpmessner/.agents/skills/design-pack -> /home/rpmessner/dev/utils/skills-rename/skills/design-pack
relink  /home/rpmessner/.agents/skills/devserve -> /home/rpmessner/dev/utils/skills-rename/skills/devserve
relink  /home/rpmessner/.agents/skills/diagnosing-bugs -> /home/rpmessner/dev/utils/skills-rename/skills/diagnosing-bugs
relink  /home/rpmessner/.agents/skills/dispatch -> /home/rpmessner/dev/utils/skills-rename/skills/dispatch
relink  /home/rpmessner/.agents/skills/domain-modeling -> /home/rpmessner/dev/utils/skills-rename/skills/domain-modeling
relink  /home/rpmessner/.agents/skills/emil-design-eng -> /home/rpmessner/dev/utils/skills-rename/skills/emil-design-eng
relink  /home/rpmessner/.agents/skills/find-animation-opportunities -> /home/rpmessner/dev/utils/skills-rename/skills/find-animation-opportunities
relink  /home/rpmessner/.agents/skills/finishing-a-development-branch -> /home/rpmessner/dev/utils/skills-rename/skills/finishing-a-development-branch
relink  /home/rpmessner/.agents/skills/flow -> /home/rpmessner/dev/utils/skills-rename/skills/flow
relink  /home/rpmessner/.agents/skills/git-guardrails-claude-code -> /home/rpmessner/dev/utils/skills-rename/skills/git-guardrails-claude-code
relink  /home/rpmessner/.agents/skills/grilling -> /home/rpmessner/dev/utils/skills-rename/skills/grilling
relink  /home/rpmessner/.agents/skills/handoff -> /home/rpmessner/dev/utils/skills-rename/skills/handoff
relink  /home/rpmessner/.agents/skills/implement -> /home/rpmessner/dev/utils/skills-rename/skills/implement
relink  /home/rpmessner/.agents/skills/improve-animations -> /home/rpmessner/dev/utils/skills-rename/skills/improve-animations
relink  /home/rpmessner/.agents/skills/improve-codebase-architecture -> /home/rpmessner/dev/utils/skills-rename/skills/improve-codebase-architecture
relink  /home/rpmessner/.agents/skills/information-architecture -> /home/rpmessner/dev/utils/skills-rename/skills/information-architecture
relink  /home/rpmessner/.agents/skills/lessons -> /home/rpmessner/dev/utils/skills-rename/skills/lessons
relink  /home/rpmessner/.agents/skills/maintain-formal-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/maintain-formal-verification-skill
relink  /home/rpmessner/.agents/skills/maintain-verification-skill -> /home/rpmessner/dev/utils/skills-rename/skills/maintain-verification-skill
relink  /home/rpmessner/.agents/skills/migrate-to-shoehorn -> /home/rpmessner/dev/utils/skills-rename/skills/migrate-to-shoehorn
relink  /home/rpmessner/.agents/skills/no-comments -> /home/rpmessner/dev/utils/skills-rename/skills/no-comments
relink  /home/rpmessner/.agents/skills/orient -> /home/rpmessner/dev/utils/skills-rename/skills/orient
relink  /home/rpmessner/.agents/skills/pick-ui-library -> /home/rpmessner/dev/utils/skills-rename/skills/pick-ui-library
relink  /home/rpmessner/.agents/skills/pr -> /home/rpmessner/dev/utils/skills-rename/skills/pr
relink  /home/rpmessner/.agents/skills/principles -> /home/rpmessner/dev/utils/skills-rename/skills/principles
relink  /home/rpmessner/.agents/skills/prototype -> /home/rpmessner/dev/utils/skills-rename/skills/prototype
relink  /home/rpmessner/.agents/skills/research -> /home/rpmessner/dev/utils/skills-rename/skills/research
relink  /home/rpmessner/.agents/skills/retro -> /home/rpmessner/dev/utils/skills-rename/skills/retro
relink  /home/rpmessner/.agents/skills/review-animations -> /home/rpmessner/dev/utils/skills-rename/skills/review-animations
relink  /home/rpmessner/.agents/skills/scaffold-exercises -> /home/rpmessner/dev/utils/skills-rename/skills/scaffold-exercises
relink  /home/rpmessner/.agents/skills/security-audit -> /home/rpmessner/dev/utils/skills-rename/skills/security-audit
relink  /home/rpmessner/.agents/skills/setup-pre-commit -> /home/rpmessner/dev/utils/skills-rename/skills/setup-pre-commit
relink  /home/rpmessner/.agents/skills/show-me -> /home/rpmessner/dev/utils/skills-rename/skills/show-me
relink  /home/rpmessner/.agents/skills/skills-sync -> /home/rpmessner/dev/utils/skills-rename/skills/skills-sync
relink  /home/rpmessner/.agents/skills/statechart -> /home/rpmessner/dev/utils/skills-rename/skills/statechart
relink  /home/rpmessner/.agents/skills/tdd -> /home/rpmessner/dev/utils/skills-rename/skills/tdd
relink  /home/rpmessner/.agents/skills/teach -> /home/rpmessner/dev/utils/skills-rename/skills/teach
link    /home/rpmessner/.agents/skills/tickets -> /home/rpmessner/dev/utils/skills-rename/skills/tickets
relink  /home/rpmessner/.agents/skills/tight-spec -> /home/rpmessner/dev/utils/skills-rename/skills/tight-spec
relink  /home/rpmessner/.agents/skills/to-tickets -> /home/rpmessner/dev/utils/skills-rename/skills/to-tickets
relink  /home/rpmessner/.agents/skills/triage -> /home/rpmessner/dev/utils/skills-rename/skills/triage
relink  /home/rpmessner/.agents/skills/ui-patterns -> /home/rpmessner/dev/utils/skills-rename/skills/ui-patterns
relink  /home/rpmessner/.agents/skills/using-git-worktrees -> /home/rpmessner/dev/utils/skills-rename/skills/using-git-worktrees
relink  /home/rpmessner/.agents/skills/ux-critique -> /home/rpmessner/dev/utils/skills-rename/skills/ux-critique
relink  /home/rpmessner/.agents/skills/ux-laws -> /home/rpmessner/dev/utils/skills-rename/skills/ux-laws
relink  /home/rpmessner/.agents/skills/verify-before-claiming -> /home/rpmessner/dev/utils/skills-rename/skills/verify-before-claiming
relink  /home/rpmessner/.agents/skills/wait-what -> /home/rpmessner/dev/utils/skills-rename/skills/wait-what
relink  /home/rpmessner/.agents/skills/walkthrough -> /home/rpmessner/dev/utils/skills-rename/skills/walkthrough
relink  /home/rpmessner/.agents/skills/wayfinder -> /home/rpmessner/dev/utils/skills-rename/skills/wayfinder
relink  /home/rpmessner/.agents/skills/wizard -> /home/rpmessner/dev/utils/skills-rename/skills/wizard
relink  /home/rpmessner/.agents/skills/writing-beats -> /home/rpmessner/dev/utils/skills-rename/skills/writing-beats
relink  /home/rpmessner/.agents/skills/writing-for-agents -> /home/rpmessner/dev/utils/skills-rename/skills/writing-for-agents
relink  /home/rpmessner/.agents/skills/writing-for-people -> /home/rpmessner/dev/utils/skills-rename/skills/writing-for-people
relink  /home/rpmessner/.agents/skills/writing-fragments -> /home/rpmessner/dev/utils/skills-rename/skills/writing-fragments
relink  /home/rpmessner/.agents/skills/writing-shape -> /home/rpmessner/dev/utils/skills-rename/skills/writing-shape
136 actions (dry run; pass --apply)
```

</details>
