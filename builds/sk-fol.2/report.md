# sk-fol.2 report

Implementation complete; ready for coordinator close-out with the verification limits below accepted by t1. No push, PR, merge, ticket edits, terminal launches or removals.

## Changed

Only `skills/orient/SKILL.md` changed. Commit: `8ea2a2546a0a92faad282c77148bce6ad5088685` on `feat/sk-fol.2-orient-hc`, base `55d5614c39f98923ae88196a76d631093db496e6`.

- Replaced legacy live-state instructions with `hc ls`, per-terminal `hc get`, `herdr-app ls` and `herdr-app status`.
- Ticket labels and coordinator parents identify builds; agent names do not. Native state/status stay separate from report/review progress. Recovery is read-only and includes recorded builds outside the current parent's children.
- Preserved ready-ticket, git, repo-extras and stale-preview assessments. Empty builds explicitly continues to the remaining reads; partial failures stay unknown.
- Description unchanged; no catalog change needed.
- With t1 approval, stale previews use `devserve ls --json` plus offline ticket reads: closed = stale; open/in-progress = retain; unreadable = unknown. The old helper is unchanged.

## Acceptance evidence

### Lists a live dispatched build with ticket and state — verified

Followed the rewritten live reads by hand at `2026-12-12T22:32:51-05:00`. `hc ls --json` returned six live terminals; `hc get` was read for all six. Extracted fields from those actual responses:

| Address | labels.ticket | parent | state | status.state | app space / tab / pane |
| --- | --- | --- | --- | --- | --- |
| t11 | dot-7zo.11 | t1 | live | working | dot-shell-cleanup / adopt:tb:t11 / adopt:p:t11 |
| t12 | dot-7zo.14 | t1 | live | working | dot-herdr-package / adopt:tb:t12 / adopt:p:t12 |
| t13 | sk-fol.2 | t1 | live | working | sk-orient / adopt:tb:t13 / adopt:p:t13 |
| t14 | docket-dnc.1 | t1 | live | working | docket-workspace / adopt:tb:t14 / adopt:p:t14 |

`t1` was the coordinator (no ticket label); `t5` was a shell (no ticket label, null status). `herdr-app status` returned `errors: []`. `herdr-app ls` matched each build address to the location above.

Actual filtered-list response from `hc ls --all --label ticket=sk-fol.2`:

```json
{"hidden_finished":0,"terminals":[{"address":"t13","agent":"pi","cwd":"/home/rpmessner/dev/utils/sk-orient","name":"sk-orient","parent":"t1","state":"live","status":"working","turn":0,"where":"sk-orient / 1"}]}
```

Relevant `hc get t13 --json` fields:

```json
{"address":"t13","cwd":"/home/rpmessner/dev/utils/sk-orient","die_with_parent":false,"labels":{"herdr.space":"sk-orient","ticket":"sk-fol.2","where":"sk-orient / 1"},"parent":"t1","state":"live","status":{"app":"pi","state":"working"},"turn":0}
```

The filtered list does not print labels; `get` supplies them. Both manuals and `hc ls/get/read --help` confirmed the documented command forms. Offline `foreman show` and `foreman doc path loop/report sk-fol.2 --json` succeeded.

### Instructions/output name no legacy runtime sources — verified

Content assertion against the final skill found no `tmux`, `systemctl`, `systemd`, `board`, `--overlay` or foreman service-unit name. The new output slots name core/app availability, terminals/parents and app locations. The live assessment above uses those fields.

### No-builds case still reports frontier and unpushed — document verified; live case deferred

The skill explicitly says **No builds running** only after a successful scan with no live or possible-unclassified builds, and says to run every remaining step. Its output always requires Frontier and Unpushed. Static assertions confirmed those instructions. A real empty-core run was not attempted because dispatched builds are live. t1 accepted this limit and will run that check after the builds are gone.

The independent reads were exercised now:

- `python3 skills/dispatch/scripts/ready-repos.py ~/dev`: exit 0; **56 repos, 276 ready tickets**. Counts: dotfiles 13, ui-o-matic 185, we_go_next_dev 11, form-engine 6, foreman 48, skills 13; other discovered repos had zero ready tickets or were untracked. Raw temporary output: `/tmp/sk-fol.2-ready.json`.
- Ran `git worktree list --porcelain`, `git for-each-ref` and per-upstream `git rev-list --count` for all 56 discovered repos. Main skills branch returned ahead 0 against cached `origin/main`; this feature branch has no upstream, hence unknown. Dotfiles' gone `origin/docs/herdr-docket-planning` produced a failed count, correctly unknown, not zero. No fetch. Raw temporary output: `/tmp/sk-fol.2-git.json`.
- None of the 56 main checkouts had `.agents/orient.md`.

### Skills gate — verified

Final post-review run:

```text
$ python3 scripts/check.py
68 skills, always-on ~2477/2500 tokens, 0 errors
$ node pi/house-guard/test.ts
[all 33 individual cases printed ok]
all ok
$ git diff --check 55d5614c39f98923ae88196a76d631093db496e6...HEAD
[no output; exit 0]
```

Commit hooks ran normally and printed `tickets valid`. No bypasses. Tracked worktree is clean; the pre-existing untracked `.pi/` remains untouched.

## Standards review

Reviewed the committed three-dot diff against the brief's base using local AGENTS/CLAUDE, writing-for-agents and the standards baseline. No Critical, Important or Minor findings; no fixes required. Scope is one existing skill, description unchanged, with dispatch retaining authority for workflow state definitions. Declined to judge: none applicable. Verdict: Ready.

## Spec review

Reviewed against sk-fol.2 and decision 21 after Standards. No implementation findings or scope creep. The preview change was explicitly approved by t1 before implementation. Declined to judge: actual empty-core execution and successful devserve enumeration, because the former would require waiting for close-out and the latter tool is absent; t1 accepted both limits. Verdict: Ready for coordinator close-out. Findings: Standards 0; Spec 0; no open Critical/Important issues.

## Not verified / remaining work

- `devserve ls --json` returns `/bin/bash: devserve: command not found` (127). Thus stale previews are **unknown**, not none. Successful preview enumeration/classification remains unverified on this machine. No install or service action attempted.
- Real no-builds execution remains for the coordinator at close-out, as agreed.
- No fresh-agent repetition tests: this is a command-reference migration, tested by actual retrieval/read commands and document assertions; the brief forbids child agents. No claim of measured model-behavior convergence.
- Full multi-repo orient recommendation/report-review recovery was not exercised; command reads and the live-build acceptance were exercised as detailed above.
- Discovered follow-up for coordinator: `skills/dispatch/scripts/preview-cleanup.py --list-stale` still calls `foreman show --overlay` for non-closed tickets. The coordinator approved avoiding it in orient and will file follow-up work. Script unchanged per scope.
- Coordinator owns publication, ticket closure and terminal cleanup.
