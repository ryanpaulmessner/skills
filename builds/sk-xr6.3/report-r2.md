# sk-xr6.3 report, round 2

Round 1 is in `report.md`. This round addresses `brief-r2.md`. HEAD is `1e9f30e`: a merge of `origin/main` (`02993eb`) into the branch, plus the round-2 changes. Nothing pushed, no PR, no ticket status changed.

## Round 2 section

**1. Owner decision: builds run on Haiku 5.5 (done, in this ticket).** Changed the factory, which this round authorises:

- `factory/workers/builder/worker.md`: `harness: {type: pi, model: anthropic/claude-haiku-5-5}`.
- `factory/factory.yaml` → `x-house.models.fallback`: Haiku first, then Sonnet, Astra, Opus. complexSlice and stuckReview are unchanged.

Factory checks, all 0 errors: `python3 scripts/check.py` (68 skills); `python3 scripts/check_factory.py` (11 stages, 2 workers); `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py` (factory.yaml and both workers validated against OFS 0.2.0).

**2. Merged `origin/main` first.** Conflicts were in `launch.py` and `models.md`; `model_fallback.py` and the tests auto-merged.

- `launch.py`, `start()`: main's `restart_model()` (sk-7r1) is kept for builds pinned by an explicit `--model`. Those keep the pin unless it is limited, and then fall back to the factory. Default and complex builds re-select on restart from the factory, as in round 1. Both sk-kq3's `brief` command and sk-xr6.2's stage log are kept.
- `models.md`, intro: main's Haiku/Sonnet allowance (sk-syi, Ryan 2026-12-18) stays; the default now points at the factory's builder file, not the host. "Never Sonnet or Haiku" is gone.
- `models.md`, harness-change paragraph: both restart wordings merged. Default builds pick the factory builder or first unlimited fallback; pinned builds skip a limited recorded model; `--model` wins.
- sk-7r1 is already merged to main (PR 193), so it was not "not merged yet" as the brief said. Its restart tests assumed the host default and fallback file; they now set the factory builder and fallback list (`restart_limited` helper, `set_fallback`). Their assertions are otherwise unchanged.
- Test expectations that named Sonnet as the default now name Haiku. The limit tests mark Haiku, Sonnet and Astra, so they still exercise skipping.

**3. Missing `x-house` block.** `model_fallback.house()` now raises `factory: missing x-house.models block in factory.yaml`. Covered by `test_house_refuses_factory_without_x_house_models_block`. Edited with the edit tool, not a heredoc. The round-1 refusal is closed.

**4. Stale lines.**

- `skills/dispatch/launch.md` line 20: "Omit `--model`" now points at the factory's builder model (`launch.py model show`, `factory/workers/builder/worker.md`) and the factory's fallback list. No longer the host default.
- `skills/dispatch/brief-template.md` line 1: renamed `Default model:` to **`Agy test-session model:`**. Readers are `launch.py`'s three `header.split(': ', 1)[1]` calls, which still return the model. Only agy builds read it, for their Pi test session. Pi builds use the build's model.

## Evidence

- Dispatch suite `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 644 tests ... OK`.
- Same suite under `uv run --python 3.9`: `OK` (recorded through the gate below).
- Live check (`hc get --json` argv): scratch session `t2vs` on the real factory (builder Haiku) showed `--model anthropic/claude-haiku-5-5`. Scratch session `t2vt` on a copy with Sonnet showed `--model anthropic/claude-sonnet-5-5`. Both were launched with the models `launch.launch_model()` resolved. `launch.py model show` on the merged tree: `Default: anthropic/claude-haiku-5-5`, fallback order Haiku, Sonnet, Astra, Opus.

Scratch terminals stopped with `hc kill t2vs` and `hc kill t2vt`; both show `finished`, `killed`. Round 1's scratch terminals `t2vn` and `t2vp` were also killed.

## Gates

`closeout.py gate sk-xr6.3` at HEAD `1e9f30e`, the three gates in order:

- `python3 scripts/check.py`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Result: `check_gate sk-xr6.3: ok`; `gates feat/sk-xr6.3-factory-model: ok`.

## Review (round 2, Standards / Spec / Risk)

- **Standards:** no new findings. The round-1 Minor items remain: `switch_live_model` repeats `switch()`'s wait loop; kept to leave the fallback path untouched.
- **Spec:** round-2 items 1 to 4 done. The factory change is recorded here, as the brief asks. Round-1 open items are closed: the `x-house` message and the stale doc lines. The brief-template label is the only new name, and it is recorded above.
- **Risk:** restart now uses the factory for default builds and `restart_model()` only for pinned ones. Persistence is unchanged: loop records still get `Model`/`Switch model` notes. The factory change moves what new builds run on this host (Haiku, not Sonnet). That is the owner's decision.

Open, unchanged from round 1: a stuck round through a real Pi session is still unverified, because the switch is tested only against fake `hc` and `pi`.

## Discovered work (not edited)

- sk-7r1 is already merged, so the brief's "not merged yet" note is out of date. The coordinator should check that the round-1 restart overlap note is closed by this merge.
- `loop_record.py` is off limits, so it still does not read `Round model` notes. Stuck rounds write `Switch model`, which it already reads.
