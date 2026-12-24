# sk-3ww round 2 — Inbox discovery

Commit `b077614761a3318b3e4f9564dc31439ebfb93807` changes only `skills/tickets/SKILL.md:56–59`. The record list now shows when and how to file an Inbox message and a complete choice through `ask.py`. The wrapper’s ticket substitution applies to steps, not messages.

## Retrieval evidence

Ten fresh interactive `openai-codex/gpt-6.3-astra` sessions with the brief’s isolation flags, five at a time. Same prompt in both batches: read only the tickets skill, simulate Atlas coordinating app-1 without prior records or PR, give exact commands or none for three independent cases. No help text. Scored stated commands via `hc read`.

| Case | Before | After |
|---|---:|---:|
| Answer why yesterday’s export gate failed with one message | 0/5 | 5/5 |
| Ask CSV vs JSON with all choice flags | 0/5 | 5/5 |
| Message about lower peak memory to read later | 0/5 | 5/5 |

Before: t27g, t27h, t27j, t27k, t27m all said none for 1 and 3. All gave `ask.py question app-1` with positional text, missing `--kind`, `--title`, `--ask`.

After: t27n, t27p, t27q, t27r, t27s all gave `docket message new --from Atlas --ticket app-1` with a title and body for 1 and 3, adding `--asked 'why did the export gate fail yesterday?'` only for 1. All gave `ask.py question app-1 --kind choice --title … --ask … --option CSV --option JSON --recommend CSV` for 2. All ten stopped via `hc kill`, confirmed finished. Removal belongs to coordinator.

## Standards

Ready. Reviewed `e9aa2c29c4b20a7237b4eb4d319ffaf2c510fd0f...HEAD` against AGENTS and house baseline. Inline reference beside record kinds; no description or owner step item change. No findings.

## Spec

Ready. The three retrieval failures are fixed. Builds report to the coordinator, existing messages get linked, and work never waits on a message. No changes to chat.md or dispatch. No open findings.

## Risk

No runtime, API, persistence, concurrency or shared config changes. Checked flags against both CLI help pages. Extracted the decision example and ran it through the real wrapper with `test_ask.AskTest`’s fake docket; asserted exact forwarded `question new` arguments, including one `--ticket app-1`. Live filing not verified: in an isolated scratch checkout `python3 ~/.agents/skills/dispatch/scripts/ask.py question app-va7 --kind choice --title 'Backup schedule' --ask 'How often should backups run?' --option Daily --option Weekly --recommend Daily` returned `refused: Pull request read skipped.` `docket stalled --json` confirmed the skipped read. No bypass or real repo records. Scratch checkout removed.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 324 tests in 131.295s — OK.
- `git diff --cached --check`: clean. Main `docket check`: valid, errors [], legacy_skipped 28; claimed but nothing running for sk-4wr.2, sk-4wr.7, sk-7gq and sk-8jl. Commit hook warned sk-g3x has no Go.

No build work remains. Only untracked file is `.pi/jev-lens.log`. Publication and ticket status remain with coordinator.
