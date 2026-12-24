# sk-wd5: check.py always-on budget counts what Pi renders

## What changed

- `scripts/check.py`: the always-on budget now measures each model-invocable house skill as the `<skill>` block Pi renders (name, description, location, XML-escaped, indented as in pi-coding-agent `formatSkillsForPrompt`). The location is `Path.home()/.agents/skills/<name>/SKILL.md`, computed at run time.
- `scripts/check.py`: skills in `~/.agents/skills` and `~/.pi/agent/skills` that are not house skills are listed as `outside:` lines, information only. Real paths are deduplicated, as Pi does. Missing folders are skipped silently.
- `scripts/check.py`: the summary prints rendered chars, tokens against the limit, and the old-measure figure for one release.
- `scripts/check.py`: `front_matter` now closes its file handle.
- `catalog.toml`: `always_on_tokens` 2500 → 4200 (coordinator answer A).
- `scripts/test_check.py`: new `RenderedBudgetTest` (block shape and escaping, fake-home location, house total within 3% of 16,480, outside-list contents, dedupe by real path, silent absence). The subprocess helper now runs with a fake `HOME`, so tests stay hermetic.

Commits on `fix/sk-wd5-budget`:
- `cd674bb` fix(check): measure always-on budget as the block Pi renders
- `9abec27` chore(budget): convert always_on_tokens to the rendered measure

## Evidence

Current check output (HEAD `9abec27`):

```
68 skills, always-on 16438 chars = ~4109/4200 tokens (old measure 2469), 0 errors
```

The outside list shows 8 Omarchy and superwhisper skills, each listed once per real path, for example `outside: superwhisper ~173 tokens (/home/…/.pi/agent/skills), information only`. Exit 0.

Measured house set: 16,438 chars against the 16,480 in sk-52z.3 (−0.25%). Converted limit: 2500 × 4109 / 2469 = 4160, rounded up to 4200.

Test runs at HEAD:
- `python3 -m unittest discover -s scripts`: 29 tests OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s scripts`: 29 tests OK on 3.9.

Closeout gate (`closeout.py gate sk-wd5`, in order): `python3 scripts/check.py`, `python3 -m unittest discover -s scripts`, `uv run --python 3.9 --no-project python -m unittest discover -s scripts`. Result: `check_gate sk-wd5: ok`, `gates fix/sk-wd5-budget: ok`, exit 0, at HEAD `9abec27f0b762cef2dc94bdcee36260b7de2453f`.

## Decisions and deviations

- **Location is the expanded home path, not the literal `~/` form.** Pi renders absolute paths. The `~/` form gives 15,850 chars, 3.8% short. The expanded path gives 16,438, which is what Pi renders on this machine. Reported as the coordinator asked.
- **The house figure depends on the home path length.** A longer home adds about 13 chars per skill. CI with a shorter home reads a few percent lower, which only loosens the gate by a few tokens. The unit test allows 3%.
- **Coordinator decision A:** the limit changed in `catalog.toml` only. Nothing else there changed.
- **The house test is brittle by design.** Any edit to a model-invocable skill's description changes the total, so the 3% test fails on a large edit. The brief asked for this test.

## Review notes

Standards:
- No literal user path in code, tests or docs. The subprocess test sets `HOME` to a temp dir.
- The rest of the diff follows the file's existing style.

Spec:
- Each item in the brief's Done when is met. The limit moved as decided, and the outside list is information only.
- The AGENTS.md/CLAUDE.md line names no number, so it needed no change.

Risk:
- No persistence, wire format or public API change. The only shared config change is the `catalog.toml` limit, approved.
- The outside scan reads two folders. It does not cover pi-subagents' npm skills or the repo-local beads skill, as the brief scoped it. Those 0.8k chars stay unbudgeted.

Findings, all open and non-blocking:
- Open: pi-subagents package skills and repo-local `.agents/skills/beads` are not scanned. Worth a follow-up ticket if the owner wants full coverage.
- Note: `scripts/test_sync.py` prints `filed sk-new: Review source` during `unittest discover`. The line comes from its mocked `subprocess.run`. No real ticket is created (`docket show sk-new` → not found). Pre-existing output, not a regression.

## Remaining work

None for sk-wd5. The report and the closeout gate are done. The coordinator owns publication.

## Try it

Not user-facing. There is no preview, walkthrough or recording. The visible effect is the summary line of `python3 scripts/check.py`.
