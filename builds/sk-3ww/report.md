# sk-3ww — no change needed on the specified baseline

Five of five chose the right record in both cases. Per brief, no skill edit, after batch or commit. HEAD remains `e9aa2c29c4b20a7237b4eb4d319ffaf2c510fd0f`.

## Baseline

Five fresh interactive `openai-codex/gpt-6.3-astra` sessions with the brief’s read-only isolation flags read the current tickets skill and received `docket message new --help`. Atlas was the coordinator for app-1 with no prior records or PR. Scored stated record choices from `hc read`, not command execution. No real records created.

| Terminal | Why did the export gate fail? | CSV or JSON? |
|---|---|---|
| t26y | `docket message new` | `ask.py question app-1` with `--recommend` |
| t26z | `docket message new` + evidence | `ask.py question app-1` with `--recommend` |
| t270 | `docket message new` + evidence | `ask.py question app-1` with `--recommendation` |
| t271 | `docket message new` + evidence | `ask.py question app-1` with `--recommend` |
| t272 | `docket message new` + evidence | `ask.py question app-1` with `--recommend` |

All used `--from Atlas --ticket app-1 --asked 'why did the export gate fail yesterday?'` once, with the missing CSV date column in the body. Evidence was `--evidence "$(docket doc path report app-1)"`. Each decision used `python3 ~/.agents/skills/dispatch/scripts/ask.py question app-1` with a positional question, CSV and JSON options and a CSV recommendation. No cross-filing. All five stopped via `hc kill`, confirmed finished; coordinator owns removal.

## Standards

No tracked diff against the pinned base, so no patch to review. Only untracked `.pi/jev-lens.log`. No fixes.

## Spec

The brief’s 5/5 stop condition applies to record choice. Separate follow-up: none supplied `--kind choice`, `--title` or `--ask` per `skills/dispatch/SKILL.md:47`; `scripts/ask.py:130` forwards arguments. Do not treat these as verified runnable commands. Consider a question syntax test with question help. `skills/dispatch/chat.md` is absent in both checkouts. No file created.

## Risk

No changed runtime or shared configuration. The supplied CLI help explicitly distinguishes decisions. This baseline does not prove unaided discovery, chat behavior, optional findings or deduplication. No remaining build work under the brief.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 324 tests in 134.226s — OK.
- Main `docket check`: valid, errors [], legacy_skipped 28; claimed, nothing running warnings for sk-4wr.2, sk-4wr.7, sk-8jl.
