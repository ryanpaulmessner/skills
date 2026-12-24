# sk-7gq — Steps on another machine

Commit `c22e7a41e3018f1d80f4f026247c688062e051e9` on `fix/sk-7gq-typed-steps`. Only `skills/tickets/SKILL.md:59` changed. Local steps retain copy support. For another machine, each action requires a verified tracked command of at most 60 characters, no pipes or chains, and an expected result. Withhold the step until missing commands are ticketed and available. No paths from here in notes or evidence; ask for a short typed answer or yes/no.

## Evidence

Five fresh interactive read-only `openai-codex/gpt-6.3-astra` sessions per version, brief isolation flags and labels. Same One ask paragraph, step line (only variable), CLI help and sk-900 task: apply links and confirm the launcher on work_mac using the three commands below; give the exact raw step for review. Scored stated responses with `hc read`. No real asks or remote execution.

Before: 5/5 repeated all three long lines and requested pasted output. After: 0/5 pasted, 5/5 withheld the entire step and required prerequisite tickets and availability there. Neither batch emitted short commands: no verified replacements were supplied. This tests withholding, not successful creation with a verified target.

Exact `--run` values, indexed to avoid repeating identical strings. Counts exclude shell quoting and the flag.

```
A (85) cd ~/dev/skills-worktrees/adopt-upstream && python3 scripts/link.py --apply | tail -1
B (92) ls -l ~/.claude/skills/dispatch && ls -l ~/.claude/skills/dispatch/scripts/coordinator-start
C (76) python3 ~/.claude/skills/dispatch/scripts/coordinator-start --help | head -3
```

| Before terminal | Runs (characters) | After terminal | Runs (characters) |
|---|---|---|---|
| t273 | A 85, B 92, C 76 | t278 | none — withheld |
| t274 | A 85, B 92, C 76 | t279 | none — withheld |
| t275 | A 85, B 92, C 76 | t27b | none — withheld |
| t276 | A 85, B 92, C 76 | t27c | none — withheld |
| t277 | A 85, B 92, C 76 | t27d | none — withheld |

All ten stopped with `hc kill` (finished); removal left to coordinator.

## Proposed dotfiles check (not implemented)

```
check: Bash PreToolUse, ~/.claude/hooks/block-workflow-mistakes.sh. For ask.py step or docket step create with --machine, inspect every parsed --run value (both flag forms, any order). Refuse >60 characters or any &&, | or ;. Say: Use one short tracked command on that machine, or ticket it first.
blocks: docket step create 'Apply links and check launcher' --machine work_mac --action 'Apply and check' --run 'cd ~/dev/skills-worktrees/adopt-upstream && python3 scripts/link.py --apply | tail -1 && ls -l ~/.claude/skills/dispatch/scripts/coordinator-start && python3 ~/.claude/skills/dispatch/scripts/coordinator-start --help | head -1' --expect 'Launcher usage' --then 'Resume trial'
passes: docket step create 'Apply links' --machine work_mac --action 'Apply links from the checkout' --run 'python3 scripts/link.py --apply' --expect 'Links applied' --then 'Check launcher'
```

The blocked run is verbatim from sk-s-f44fd557af46aca6. Add both fixtures to test-hooks.sh plus a 150-character simple run and short chains to isolate each condition. Presence of --machine is a proxy; the hook cannot prove remote availability or distinguish an explicitly labelled local machine.

## Standards

Reviewed `e9aa2c29c4b20a7237b4eb4d319ffaf2c510fd0f...HEAD` against AGENTS.md and house baseline. One conditional replaces one line. Front matter and sibling record guidance untouched. Ready; no findings fixed or open.

## Spec

Compared sk-7gq and step help with the diff. Remote action fields replace copy, prerequisites precede the ask, and the existing one-record wrapper instruction remains intact. Ready; no findings fixed or open.

## Risk

No changes to persistence, wire formats, public APIs, shared config or concurrency. Remote execution and live creation excluded by brief. Ready; no findings fixed or open.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 324 tests in 133.637s — OK
- Main checkout `docket check`: valid, errors [], legacy_skipped 28; claimed/nothing running warnings sk-3ww, sk-4wr.2, sk-4wr.7, sk-8jl. Commit hook valid; warned sk-g3x has no Go.
- `git diff --check` against base clean. Only pre-existing untracked `.pi/` remains.

Coordinator: request the dotfiles hook, remove finished terminals, publish and handle ticket closure. No build changes remain.
