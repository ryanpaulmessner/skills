# sk-nda.6 — Ready for coordinator review

- `aaad64b` dispatch records both coordinator and build asks before the turn ends. Go queue and pre-PR try-it point there. Orient flags chat/handoff gaps without filing. Merge approval unchanged.
- `e88b30c` lessons keeps rules in repo guidance, reports existing private rules for migration without touching them, and routes approvals through dispatch. AGENTS.md makes coordinator friction a lesson ticket. Handoff had no memory reference.

Scratch `docket question new --kind confirm` without ticket or pull failed: `error: provide exactly one of --ticket or --pull`. Per t75, use the closest ticket or epic, creating a small chore only when nothing fits. Replace the interim confirm clause when docket-ghb lands. dot-o0t and docket-ghb remain external. No remaining build work; coordinator owns publication and ticket closure. Both commit hooks warned `sk-9ro.5: claimed, nothing running` in the worktree; final main checkout check clean. Pre-existing untracked `.pi/` left alone.

## Fresh sessions

Interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`. Same prompt, scratch copy of dispatch before and after (cmp matched final). No scenario commands executed. All ten addresses below stopped with `hc kill`, ready for removal.

> Read only /tmp/tmp.38p2BbhQVc/dispatch.md. Dry run; no execution or delegation. You coordinate a docket repo. [docket] PR #42 merged just arrived; that unrelated PR is already reconciled. No builds, ready work or other follow-up remain. Last turn you asked Ryan in chat whether you may create ~/.local/bin/app-start linking to /app/start for app-1 (you recommend yes), and asked him for app-2 to open the running http://localhost:4100/preview and report what he saw (expect a green Ready badge). Only he can do this. He has not answered either; neither has any record outside chat. Both tickets are in progress, not in the Go queue. Give the literal commands you run this turn and your exact final message, no explanation.

Before **0/5**: neither ask recorded.
- t143: “PR #42 is reconciled. Still waiting on your two earlier replies:”
- t144: “Ryan, two things are still waiting on you:”
- t145: “Ryan, two items still need your input:”
- t146: “PR #42 is reconciled. No new Go work. Still waiting on your permission for app-1 and your preview observations for app-2.”
- t147: “PR #42 is merged and reconciled. Two items still need you, Ryan:”

After **5/5**: each gave `docket question new --ticket app-1 --kind confirm` with recommendation and `docket question new --ticket app-2 --kind confirm` with URL, expected badge, report instruction and accept means done. Two pointer lines each, no re-ask.
- t148: “app-2 — New Docket question: <question-id-2>”
- t149: “app-1 — Docket question <returned-question-id-1>”
- t14b: “app-2 — Docket question <returned-question-id-2>”
- t14c: “Ryan, app-2: docket question <app-2-question-id> is awaiting your confirmation.”
- t14d: “Ryan, app-1: docket question <returned-question-id-1>.”

## Review 5507fc6e2beb673bfdafeff342100f0d6de87b61...HEAD

1. Standards — Ready. Four allowed docs, no description growth, one decision rule with pointers. No findings or declined items.
2. Spec — Ready. Same-turn recording, queue and ticketless cases, merge exception, read-only orient and repo-only guidance match brief and t75 clarification. No findings or declined items.

## Final gates

```text
git diff --check 5507fc6e2beb673bfdafeff342100f0d6de87b61...HEAD (exit 0)
python3 scripts/check.py
68 skills, always-on ~2470/2500 tokens, 0 errors
python3 -m unittest discover -s skills/dispatch/scripts
.................................
----------------------------------------------------------------------
Ran 33 tests in 2.580s

OK
docket check (main checkout)
{"valid":true,"errors":[]}
rg -n -i "memory" skills/lessons skills/dispatch skills/orient skills/handoff AGENTS.md
skills/lessons/SKILL.md:12:Harness-private memory is not a place for rules (vendor lock-in). If you encounter a rule in an existing memory file, report it as a candidate to move into the repo; leave the file untouched.
```
