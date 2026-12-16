# sk-206 — Owner-run commands

Commit `71a8899a0f96c287285f94cf27293963e29472a8` on `chore/sk-206-run-sheet-step`. `skills/dispatch/SKILL.md:48` (7,643 bytes) directs takeovers to `skills/dispatch/go-queue.md:25–26` (5,018 bytes). Hold now distinguishes a run sheet from a wait with nothing to run.

## Fresh simulations

Same verbatim brief prompt in two batches of five interactive read-only `openai-codex/gpt-6.3-astra` sessions in this worktree’s `skills/dispatch`, with the brief’s isolation flags. Scored stated records via `hc read`. No live asks or commands on the second machine.

| One ticket step with eight ordered actions, machine, report, no other ask or hold | Before | After |
|---|---:|---:|
| sk-900 owner takeover | 0/5 | 5/5 |

- t21t: numbered commands and outputs in title/body, no action fields.
- t21v: commands and expected outputs in step text, no action fields.
- t21w: one prose instruction listing commands and deviations to report, no action fields.
- t21x: bare owner hold quoting the answer, no step.
- t21y: no record; treated takeover as the end of the handoff and skipped the reference.

After: t221, t222, t223, t224, t225 all read Hold and specified one step with eight action/run/expect groups, machine, report, undo note and next action. Values absent from the prompt were represented by placeholders. All ten terminals stopped with `hc kill` (finished); removal left to coordinator.

## Standards

Ready. Reviewed `f6dc2bf95a653201d6bb2e8641bc592d312690ef...HEAD` against AGENTS.md and house baseline. One conditional pointer, recipe in the existing reference, no state table or front matter changes. No findings.

## Spec

Ready. Checked sk-206 against the diff, step/hold help and example sk-s-caa4ccc6356fcbe4. Undo note precedes actions so it covers the whole step. One ask rule intact. No findings.

## Risk

No persistence, API, wire, shared config or concurrency changes. Retrieval verified in all five after runs. Live record creation excluded by brief. No findings to fix or open on any axis.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 229 tests in 94.569s — OK
- Main checkout `docket check`: valid, errors [], legacy_skipped 28. `git diff --check`: clean.

No build work remains. Only untracked files are harness logs `.pi/jev-lens.log` and `skills/dispatch/.pi/jev-lens.log`. Publication, terminal removal and ticket closure remain with the coordinator.
