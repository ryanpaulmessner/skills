# Report: sk-i4k.2 — Spec: first SkillOpt experiment on one house skill

Status: complete. Design: None (no user-visible change), so no Try it block and no browser checks. No child sessions were started. No `hc` terminals were started or killed.

## What changed

Branch `docs/sk-i4k.2-skillopt-spec` in `~/dev/utils/i4k2-skillopt-spec`, three commits on top of `206fc0d`:

- `8130191` docs(sk-i4k.2): draft SkillOpt first-experiment spec — `docs/specs/skillopt-first-experiment.md` (new)
- `5ad34ce` docs(sk-i4k.2): add design pack — `docs/specs/skillopt-first-experiment.design.md` (new)
- `e94ac75` docs(sk-i4k.2): tie SkillOpt install to owner decision 10 (spec only)

Nothing under `skills/`, `catalog.toml`, `research/`, `factory/` or `pi/` changed. No installs, model calls, rollouts or ticket changes.

The spec scopes one manual run: skill `code-review` (review-giving half, `merge` mode), 12 seeded fixtures in train/selection/test splits of 4 (each split: one Standards, one Spec, one Risk seeded fixture plus one clean control), harness `codex exec` on the ChatGPT/Codex subscription, optimizer on the same account, no dollar spend. It sets the ceiling (30 target attempts including retries, 3 optimizer calls, owner-set Codex quota), the stop rule, a verdict table with numbers (go needs a candidate selection margin of at least 0.08, no test item dropping, no guardrail violation, `check.py` passing), acceptance checks in Phase 0a (no spend) and Phase 0b (quota, separate approval), a Later list, and ten owner decisions with options and recommendations.

The design pack has Data (not skipped, since the brief asks for fixtures, labels and scores; the spec changes no table), State (the experiment-run machine, checked with `statechart`: all rules hold, NoDeadlock included), Flow (sequence diagram with hook points marked) and UI (skipped: no page changes).

## Evidence

- **statechart run.** The toolchain was already installed through mise. I set `TLA2TOOLS` and `JAVA` to the existing paths, so nothing was installed. Result: "TLC reached 55 states and 125 steps"; TypeOK, NoSpendBeforeApproval, AcceptNeedsCleanRun, AcceptOnlyAfterDecide and NoDeadlock hold. The model, config, view, chart and report are in `builds/sk-i4k.2/evidence/statechart/`.
- **Gates at HEAD `e94ac75`** (from `builds/sk-i4k.2/gates.json`, tip `e94ac75dd1c46df864b5f5808617e0950e5c8c4b`, base recorded by closeout as `38b8fc8`):
  - `python3 scripts/check.py` → exit 0, `68 skills, always-on ~2469/2500 tokens, 0 errors`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → exit 0 (earlier run at `5ad34ce`: Ran 677 tests, OK)
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` → exit 0
- **Name check.** No owner name, email or private repo names in the two spec files (grep exit 1).
- `git diff --check` clean.

Note: the brief asks for a diff against `206fc0d`; closeout records its base as `38b8fc8` (current main at gate time). The gates ran against the spec commits.

## Review notes

Review was run by the build session itself, not by subagents (none authorized). Standards and Spec axes were read against `skills/tight-spec` and `skills/design-pack` formats, the brief's Done-when list, and `research/skillopt.md`.

**Standards**
- Fixed (Important): the spec had an inconsistency between the attempt cap and "retry each"; it now caps 30 attempts including retries.
- Fixed (Important): the guardrail list included a false-positive case, which belongs in precision; removed.
- Fixed (Important): an acceptance check cited a wrong owner-decision number.
- Fixed (Important): the ask-first boundary on installs conflicted with owner decision 10; now tied to decision 10.
- Open (Minor): the design pack's Data part is drawn although its skip test does not hold. The brief asks for it, so I drew it and noted why in the file.

**Spec**
- All Done-when items are present: skill, dataset, scorer, harness, account, spend ceiling, stop rule, numeric go/no-go, Decisions for the owner, acceptance checks.
- Traceability: each acceptance check maps to a spec decision or a verdict-table line (checked by reading).

**Risk**: not run. The diff is documentation only; it touches no persistence, wire format, public API, shared config or concurrency.

**Unverified / open**
- Builder check (`tight-spec/references/builder-check.md`) was not run with a fresh read-only reader; no subagents were authorized. The spec was read as the builder instead. A fresh read is recommended before approval.
- SkillOpt trainer audit (`trainer.py`, `slow_update.py`, `gate.py` at pin `1bbd797`) is not done. It is Phase 0a acceptance check 5, as the 2026-12-19 refresh asked.
- Target model `gpt-6.3-astra` comes from builds records, not from a `codex exec` check. Owner decision 4 and Phase 0b verify it.
- Whether house hooks load inside `codex exec` is unknown. Acceptance check 7 and owner decision 7 cover it.
- Codex quota per attempt is unmeasured; owner decision 6 sets the number after Phase 0b.
- Owner decision 6 assumes Codex output exposes a usage figure. If it does not, the spec says the run is not approved.
- Mermaid blocks not rendered (no `mmdc` installed); checked by reading. The statechart chart is from the tool itself.

## Process incident (for the coordinator to know)

I started the first closeout gate run (`closeout.py gate sk-i4k.2`, pid 889290) at `5ad34ce`. Before restarting it at `e94ac75` I ran a `pkill -f` with a broad pattern. It matched my own shell (exit 143), so the second pattern never ran. The first run's processes (889288, 889290) were mine and stopped. An unrelated `closeout.py gate sk-sij` run (pids 29550, 29551, 29553, started 01:26:50) was still alive afterwards and later finished on its own; I did not touch it. I will use exact pids in future.

## Remaining work

Nothing in this build. The build is complete at the spec stage; remaining items are for owner decisions and follow-up tickets:

1. Owner decisions 1–10 (spec approval; Phase 0a; fixtures; target and optimizer models; quota ceiling; hook-failure policy; gate numbers; phase split; SkillOpt install).
2. Fresh builder check of the spec.
3. Open-work tickets the coordinator files (none created here): trainer audit at pin; Codex hook proof; Codex quota measurement; fixture and scorer build (after Phase 0a approval).

## Commit SHAs

`8130191`, `5ad34ce`, `e94ac75` (HEAD).

## Final gate output (closeout, tip `e94ac75`)

```
check_gate sk-i4k.2: ok
gates docs/sk-i4k.2-skillopt-spec: ok
gates.json: [python3 scripts/check.py: exit 0] [nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts: exit 0] [uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts: exit 0]
```

Command list passed to closeout:

```
python3 scripts/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

Report path: `~/dev/utils/skills/builds/sk-i4k.2/report.md`
