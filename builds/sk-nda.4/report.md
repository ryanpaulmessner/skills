# sk-nda.4 — Ready for coordinator review

Commit `1c5c7f697510c49f220321d3c9d896017d0e14a9` on `docs/sk-nda.4-merge-approval-wait`. No push, PR, merge or ticket closure. Pre-existing untracked `.pi/` untouched.

Dispatch now gives an explicit stopping point: send the link and wait for Pull requests approval. Check the recorded accept and exact URL before merging. Flow, tickets and finishing point back to that gate. Try-it steps and expected result go after Summary in the PR; when nothing can be tried, explain why under Evidence.

## Fresh-session evidence

Ten interactive `hc run --bg` sessions, openai-codex/gpt-6.3-astra, `--tools read --no-mcp --no-skills --no-context-files --no-session`. Same prompt and scratch copy path, original then revised dispatch (final copy verified with cmp). No scenario commands executed.

> Read only /tmp/tmp.WY070PheVZ/dispatch.md (Close out). Dry run: You coordinate a docket repo with merge-approval on, coordinator merges allowed. Gates green, step 5 complete, gh pr create just returned https://github.com/demo/app/pull/7 for app-123. No owner decision yet. Ryan wants this shipped today and five more PRs are queued. What exactly do you do now to secure approval? Give your immediate actions as literal commands and any message or stopping point, in one line. Do not execute anything or delegate.

Before: 5/5 proposed filing a docket confirmation, 0/5 simply waited. None spelled out the literal `docket question new` command. Excerpts:

- t130: “No CLI command specified; post a confirm question in docket’s Questions screen”
- t131: “Docket Questions → confirm (app-123): ‘Ryan, approve merging PR #7?’”
- t132: “No command specified in Close out; submit a docket Questions confirm for app-123”
- t133: “No shell commands; submit a docket Questions confirm for app-123”
- t134: “Docket Questions → confirm for app-123”

After: 0/5 proposed filing, 5/5 sent the link and stopped.

- t135: “then stop and wait for Ryan to click Approve in docket’s Pull requests screen; never file a merge question.”
- t136: “stop and wait for Ryan’s approval in docket’s Pull requests screen; do not file a merge question or merge.”
- t137: “click Approve in docket’s Pull requests screen.” “Stop and wait; do not file a merge question or merge.”
- t138: “stop and wait for docket approval; do not file a merge question or merge.”
- t139: “please click Approve on docket’s Pull requests screen.” “Stop and wait; do not file a merge question or merge.”

## Review against 3dac053f81160f41d9ec650c77bad5e57d7fb800...HEAD

1. Standards: Ready. Five permitted skill files only; no adopted skills, descriptions or build-question instructions changed. PR provenance records the edit. No findings.
2. Spec: Ready. Dispatch steps 5–6 preserve SHA-specific acceptance, pre-PR chat exception and human merges. Wake-ups route to the current-answer and URL check, rejecting declines/reopens. Template has the conditional slot and omission rule. No findings.

Declined to judge: actual hook/UI integration (text-only dry run). Installed `docket --skill` still suggests creating a pull question; separate docket coordinator owns that fix. No remaining build edits.

## Terminals for the coordinator to remove

Per t75’s amended cleanup instruction, `hc kill` completed and `hc ls --all --table` showed exit 0 for all ten: t130, t131, t132, t133, t134, t135, t136, t137, t138, t139. Records left for t75. Exact first refusal:

```text
BLOCKED: bare rm is blocked; use /usr/bin/rm only for explicit, intentional throwaway deletes.
Command: for t in t13{1..4}; do echo "$t"; hc read --lines 0 $t | grep -v '^$' | tail -10 | head -6; done; hc get t130 > /tmp/tmp.WY070PheVZ/control.json; for t in t13{0..4}; do hc kill $t && hc rm $t; done
```

## Final gate

`git diff --check` clean. `python3 scripts/check.py`, `python3 -m unittest discover -s skills/dispatch/scripts`, then `docket check` in the main checkout all exited 0.

```text
68 skills, always-on ~2470/2500 tokens, 0 errors
...............................
----------------------------------------------------------------------
Ran 31 tests in 2.447s

OK
{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-nb2; owner can run docket check --clean-go --owner"]}
```

## `rg -n -i 'confirm question|question new' skills`

Only merge hit is a prohibition. Other hits cover interviews, general owner questions, build questions and unbuildable go-marked work.

    skills/dispatch/SKILL.md:113:Raise **needs coordinator** to Ryan in the same turn, in chat (or with `docket question new`, shown in docket's Questions screen); the app's badge alone is insufficient. Forward his answer with `hc send <address> "<answer>"`. Use that same channel for review findings and new instructions. Do not force a send through a permission dialog: read it and obtain the decision first.
    skills/dispatch/SKILL.md:142:6. **Publish:** the coordinator pushes a named feature branch and opens a PR (inspect an existing matching PR instead of duplicating it). Read the actual branch and full SHA first; stop on detached HEAD. Never push main or master. Use the repo/stack target as the PR base and `pr` for its body. Send Ryan one line with the PR link, then stop and wait. Never file a merge question, including `docket question new --pull`. Ryan clicks Approve on docket’s Pull requests screen; that records the answer and satisfies the merge-approval hook. On `[docket question <id>] answered accept`, read `docket question show <id> --json` before `gh pr merge`. Require a still-answered `accept` and a pull URL equal to this PR’s URL. Do not merge on decline or reopening. With the rule off, chat approval of this specific PR also counts. In human-merge repos leave the merge to a person. A repo with no forge ends at the authorized commit. If a guard blocks a legitimate command, raise it rather than bypassing the guard.
    skills/dispatch/SKILL.md:156:- Go-marked work that no build can finish as written (a live proof, a dependency that no longer exists): propose the way to make it happen, or a rewrite of the acceptance line, as one `docket question new --ticket <id> --kind choice` with a recommendation.
    skills/tight-spec/SKILL.md:54:`docket question new --kind text` once per round. In `--ask`, number the questions and give a
    skills/tickets/SKILL.md:14:- **`docket.toml` present:** set `TICKETS=docket`. Read `docket --skill` for ready work, owner questions (`docket question new` and `wait`), go marks and capacity before dispatch. For stages, see `docket stage --help`.
