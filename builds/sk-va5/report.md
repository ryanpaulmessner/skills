# sk-va5 build report

## What changed

- `skills/tickets/SKILL.md` now gives the three-line filing rule: check for open epics in one command, attach to a fitting epic with `--parent`, or create the epic first for a multi-ticket request. Standalone is for one-off fixes or work that neither splits nor fits an epic.
- `skills/to-tickets/SKILL.md` follows the same rule while preserving the existing source-ticket path. `skills/dispatch/SKILL.md`, `skills/dispatch/closeout.md`, and `skills/lessons/SKILL.md` point their filing paths to the rule.
- No Docket code, existing tickets, or skill descriptions changed. No script changed, so no script test was added.

## Evidence

Six fresh read-only `openai-codex/gpt-6.2-sol` sessions ran the same two independent prompts before and after: file three related search-filter keyboard fixes; file a one-off CSV-header typo. The agents produced ordered Docket commands against fixtures and did not execute them.

| Check | Before | After |
|---|---:|---:|
| Create one epic and attach three children when no epic fits | 2/2 | 2/2 |
| Reuse the fitting open epic and attach three children | 1/1 | 1/1 |
| File the one-off without `--parent` | 3/3 | 3/3 |
| Use `docket ls --type epic --status open --json` before both filings | 0/3 | 3/3 |

The baseline already got the parent choices right in these fixtures; it did not consistently check open epics. For the multi-ticket request, its lookup ranged from an unfiltered `ls` to `show app-102` or a `jq` filter; all three omitted an open-epic lookup for the standalone request. The new wording made the lookup consistent without changing the correct parent choices. Separately, I ran the documented `ls` command in the main checkout and confirmed the output statuses; `docket new --help` confirms `--parent` and `--type epic`.

| Fixture | Before terminal | After terminal |
|---|---|---|
| Open epics, none fits | `t360` | `t365` |
| Fitting open epic `app-102` | `t361` | `t366` |
| No open epics | `t362` | `t367` |

All six test terminals were stopped with `hc kill`; removal is left to the coordinator.

## Review

- **Standards — Ready.** No findings. Reviewed the five-file diff against `178f10dbea0a016088b58b4fd1da929d0f98ab14`: one authoritative filing rule, entry-point pointers, unchanged descriptions, no unrelated edits.
- **Spec — Ready.** No findings. The rule preserves the owner's standalone exceptions, puts epic creation before its children, and covers report follow-ups and lessons. The drills cover the two requested cases and both epic paths. Real `docket new` calls and publication were out of scope; the evidence is read-only.
- **Risk — not applicable.** No persistence, public API, wire format, shared runtime configuration, or concurrency changed. The existing CLI syntax was confirmed read-only.

No implementation work remains. Publication and ticket closure belong to the coordinator.

## Commit and final gate

Passing HEAD: `7ea1224b30e6b56d044f60535d4a1415c3b84536` (`docs/sk-va5-epic-default`). Working tree clean. The exact ordered gate list is `python3 scripts/check.py` only. The direct run reported `68 skills, always-on 16438 chars = ~4109/4200 tokens (old measure 2469), 0 errors`. Post-commit receipt: `builds/sk-va5/gates.json`, exit 0 at that HEAD.

```sh
(cd "$HOME/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-va5 --gate 'python3 scripts/check.py')
```

```text
check_gate sk-va5: ok
gates docs/sk-va5-epic-default: ok
```

`git diff --check` passed. `docket check` returned `valid: true` with no errors and unrelated tracker warnings.
