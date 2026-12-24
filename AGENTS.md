# House skills

One rationalized agent skill set for Claude Code and pi, built from pinned upstream sources plus my own skills. This repo is the only skill source linked into `~/.claude/skills` and `~/.agents/skills` (pi reads the latter).

## Layout

- `skills/<name>/SKILL.md` — flat, one dir per house skill. `name:` in front matter must equal the dir name (lowercase, hyphens).
- `catalog.toml` — the manifest. Every house skill has exactly one `[[skill]]` entry: `job`, `mode` (`own` | `adopt` | `adapt` | `merge`), and `from` (source refs `source:path`). Upstream skills deliberately not taken are `[[drop]]` entries with a `reason`. `[sources.*]` pin each upstream to a full commit; optional `scope` limits it to a subtree.
- `scripts/check.py` — the gate: manifest ↔ dirs coverage, every `from`/drop ref resolves under its source path (globs allowed), every upstream SKILL.md dir in scope is covered by a `[[skill]]` or `[[drop]]` ref, no name collisions, name rules, always-on description token budget. Run before any commit.
- `scripts/link.py` — links exactly the house skills into the harness dirs, prunes links that point into this repo but no longer exist, and then runs `skills/dispatch/scripts/docket_contract.py` to check the installed Docket's contract and declare the launcher in `~/.config/docket/consumer-contract/launcher.json` (never touching `guard-hook.json`; only that script writes `launcher.json`). Dry run by default; `--apply` makes the changes, and exits nonzero with the reason, leaving the old declaration, if the check fails.
- `scripts/sync.py` — fetches sources and writes `reports/YYYY-MM-DD.md`: pin bumps for adopted skills, diff digests for adapted/merged ones, unmapped upstream skills. `--file-tickets` files one ticket per candidate; `--bump <source> <commit>` rewrites a pin. Driven by the `skills-sync` skill.
- `pi/house-guard/` — pi extension that runs the command hooks in both `~/.claude/hooks/` and `~/.claude/docket-hooks/` (whichever exist; the one source of truth) on every pi `bash` call and checks `edit` and `write` with `docket-owner.py`; fails closed if a pre-command hook cannot run. At turn end it runs `recorded-asks.py` and `stalled-go.py`, continues once on a block and reports hook failures without requiring another turn. Test: `node pi/house-guard/test.ts`. Live Pi write check in a scratch repo: `python3 pi/house-guard/live.py`. Try for one run: `pi -e pi/house-guard`; enabled for every run by its path in the `packages` list of `~/.pi/agent/settings.json`.

## Rules

- House scripts require Python 3.9+. Check the minimum with `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`; repeat with `-s scripts`. `run_tests.py` runs each `test*.py` module in its own process, a quarter of the cores at a time, and exits nonzero on any failure.

- This repo’s coordinator treats friction in its own loop as a defect in the skills and files a lesson ticket here.
- Sources live read-only in `~/dev/utils/skill-sources/`; never edit them, never link them into a harness.
- Adopted skills are vendored copies, byte-identical to the pinned source except a provenance comment. Adapted and merged skills carry a provenance comment listing every source ref and pin.
- One skill per job. Before adding a skill, check `catalog.toml` for an existing job; extend that skill instead.
- Keep always-on cost low: descriptions are one or two sentences with concrete triggers. Long reference material goes in files the skill loads on demand.
- Decisions about what to take from upstream are tickets (`docket new` in `tickets/`), not ad hoc notes.



<!-- BEGIN FOREMAN -->
## Tickets

Use `docket` for tickets and document paths. Run `docket check` after edits. See the globally linked `tickets` skill (`~/.agents/skills/tickets/SKILL.md`).
<!-- END FOREMAN -->
