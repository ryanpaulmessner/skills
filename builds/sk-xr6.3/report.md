# sk-xr6.3 report: builder model comes from the factory

Status: complete against Done when. Three open items are listed under Review notes; none blocks the brief's criteria.

Branch `feat/sk-xr6.3-factory-model`, HEAD `27c35c3`. Commits:

- `6c5862b` dispatch: read builder, fallback and stuck-review models from the factory
- `3f75410` dispatch: launch builds on the factory model; --complex, stuck-review Fable; model set gone
- `27c35c3` docs(dispatch): models.md reads the builder, fallback and stuck-review rules from the factory

No user-facing change, so no preview, walkthrough or Try it block. Nothing was pushed, no PR opened, no ticket status changed.

## What changed

- **Builder model.** `launch.py` reads the builder's `harness.type` and `harness.model` from `factory/workers/builder/worker.md`. Editing that file changes the next launch or restart with no other edit.
- **Factory rules.** `model_fallback.house()` reads `x-house.models` from `factory/factory.yaml` (`fallback`, `complexSlice`, `stuckReview`). It reuses `scripts/check_factory.py`'s stdlib loader and runs `check_factory()`, so a broken factory refuses every launch. `order()` now returns the factory's fallback list.
- **Limits.** The fallback walk skips limited and unlisted entries, starting after the builder or complex model. The first-turn limit marking from sk-vat is unchanged and now reads the factory list. `limited.json` stays per host.
- **`--complex`** (new on `go` and `prepare`). The coordinator passes it for really complex slices. It starts on the factory's `complexSlice` model and records `Model policy: complex`, which restart honours. It conflicts with `--model` and `--self`.
- **Stuck review.** A round whose fix-round count exceeds `stuckReview.afterFixRounds` (3) runs on the newest Fable from `pi --list-models fable`, chosen by version tuple (on this host `claude-fable-5-2`). A stopped build launches on it. A live Pi build gets `/model <fable>` typed and confirmed on screen (plus `/bifrost pin` when installed) before the brief is sent. If no Fable is listed, the round refuses with the blocker. A live agy build refuses, because harness changes can't happen in place. The change is recorded as `- Switch model:`, which `loop_record` already reads as the current model.
- **`model set`** refuses and points at `factory/workers/builder/worker.md`. `model show` prints the builder, the source file, the fallback order and each live build's pin.
- **`restart` without `--model`** uses the same selection as a new launch (factory builder, then the fallback list). This is the sk-7r1 overlap: implemented here against the factory. Restart still records `Restart model` and does not rewrite the `Model` line, as before.
- **`DISPATCH_FACTORY_DIR`** overrides the factory directory. Tests use it for a per-test copy. It follows the existing `DISPATCH_*` knobs.
- **`models.md`** now points at the factory for the builder, fallback, complex and stuck rules, and drops the `model set` and host-file procedure.

### Old host files: ignored, not migrated

`${XDG_STATE_HOME}/dispatch/model` and `.../dispatch/fallback` are ignored. `model show` names them as `Ignored:` so they can be deleted. **On this host the model file says `anthropic/claude-haiku-5-5`**, so the next builds use the factory's `anthropic/claude-sonnet-5-5` instead. That is decision 17, but it changes what gets built here. Confirm or delete the file.

## Evidence

Tests (written first, red, then green). In `test_launch.py` and `test_model_fallback.py`:

- Changing the worker's builder model changes the next start's `hc run` model with no other edit (`test_builder_model_comes_from_worker_file_on_next_launch`).
- `--model` overrides one launch; the next build uses the worker's model (`test_model_flag_overrides_one_launch`).
- A limited builder falls back through the factory list, skipping limited entries (`test_limited_builder_falls_back_through_factory_list_skipping_limited`). With no listed fallback it proposes one question and writes nothing.
- `--complex` picks Opus, and refuses `--model` (`test_complex_slice_*`).
- Stuck review after 3 fix rounds picks the newest Fable: new terminal (`test_stuck_review_round_launches_newest_fable`), live build switched first (`test_stuck_round_switches_live_build_to_newest_fable_before_sending`), below 3 unchanged (`test_round_below_three_fix_rounds_keeps_the_live_model`), refuses with no Fable (`test_stuck_review_refuses_without_a_listed_fable`).
- `model set` refuses with the worker-file pointer; old host files are ignored (`test_model_set_is_gone_*`, `test_old_host_default_and_fallback_files_are_ignored`).
- `restart` without `--model` uses the factory (`test_restart_without_model_uses_factory_builder`).
- Factory reader: builder, fallback, complex and stuck rule; an edited builder is picked up; a factory missing `complexSlice` is refused; newest-Fable selection (`test_model_fallback.py`).
- `test_harness_question` previously limited the old host default; it now limits the factory builder read from the worker file.

Gates:

- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 607 tests ... OK`
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 607 tests ... OK`
- Recorded: `closeout.py gate sk-xr6.3` with the three commands above, in order: `check_gate sk-xr6.3: ok`, `gates feat/sk-xr6.3-factory-model: ok`, at HEAD `27c35c3`.

Live check (`hc get --json` argv):

- `launch.py model show` on this host: `Default: anthropic/claude-sonnet-5-5`, `Source: .../factory/workers/builder/worker.md`, `Ignored: .../dispatch/model`.
- Scratch copies: `/tmp/sk-xr6.3-scratch/a` is the unchanged factory; `/tmp/sk-xr6.3-scratch/b` has the builder changed to `anthropic/claude-opus-5-5`. `launch.launch_model()` resolves `sonnet` for `a` and `opus` for `b`.
- Scratch terminal `t2vn` (copy `a`), argv `pi --model anthropic/claude-sonnet-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`.
- Scratch terminal `t2vp` (copy `b`), argv `pi --model anthropic/claude-opus-5-5 --tools read --no-mcp --no-skills --no-context-files --no-session`.
- Caveat: a full `launch.py go` needs real docket claims, which a build can't run against a scratch repo. The scratch argv is the authorized read-only form, built from `launch_model()`'s output, not from a full `go`.

Scratch terminals stopped with `hc kill t2vn` and `hc kill t2vp`; both show `state: finished, reason: killed`. Live terminal `t2vc` carries `ticket=sk-xr6.3` and is this build's parent; I did not touch it.

## Review notes

Review run in-session on `420a309..HEAD`, one axis at a time.

### Standards

Fixed: none needed.

Open (Minor):

- `switch_live_model` repeats the bounded wait loop from `switch()`'s `wait_screen`. I kept the fallback path untouched rather than refactor it under this ticket.
- A factory without an `x-house` block fails with `launch: 'x-house'` through `main()`'s generic handler, not a message naming the missing block. I tried to fix this (a `manifest.get` guard plus a test) and the house guard refused the bash command. Refusal: `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` The command was a Python heredoc editing `model_fallback.py` and `test_model_fallback.py`. Per the brief I did not retry it or route around it. Nothing from that command landed; the tree is at the committed state.

### Spec

All items in Tickets and Skills are implemented as listed above. Scope held to the allowed files plus `models.md`.

Open (discovered, not edited):

- `skills/dispatch/launch.md` line 20 still says "Omit `--model` to use the host default (`launch.py model show`)". It is outside the allowed scope. The coordinator should file it.
- `skills/dispatch/brief-template.md` line 1 is still `Default model: google-ai-ultra/gemini-4-neon`. The launcher still reads it as the test-session model for agy builds, but it is no longer a default. The label is stale.
- Decision for the coordinator: `models.md` said "Never Sonnet or Haiku in Pi". That line conflicts with the factory, whose builder and first fallback are Sonnet. I removed it from `models.md` because the factory decides what builds run. Confirm the rule is retired.
- Decision for the coordinator: `--complex` is a flag I chose. The spec leaves how a complex slice is identified to the coordinator. If you want it inferred from docket labels or the brief instead, say so.

### Risk

- Persistence: loop records gain `- Switch model:` notes for stuck rounds. `loop_record.fields` (via `apply_restarts`) reads them as the current model, and the stuck-round test checks it. Verified by running code.
- Public API: `model set` is now a refusal; `--complex` is new; `DISPATCH_FACTORY_DIR` is a new override. Dev and test knob, not a user setting.
- Shared config: a broken factory now refuses every launch and restart. That is the intended fail-closed behaviour, but a typo in `worker.md` stops dispatch until fixed.
- Concurrency: `record_model` writes under the loop lock held by `prepared()`. The live `/model` switch runs in the same window as the existing send.
- Residual: `loop_record.py` is off limits (sk-xr6.2), so it still has no `Round model` reader. The stuck round uses `Switch model`, which it already reads, so nothing is missing.

### Remaining work

None in scope. Open items above: the `x-house` message, the `launch.md` line, the `brief-template.md` label, the two decisions, and the sk-7r1 merge.

Expected conflict for sk-7r1: its restart and fallback changes touch the same `start()` and `fallback` lines. Resolve in this direction: restart without `--model` uses `launch_model()`, which reads the factory.

Unverified: a stuck round through a real Pi session. The `/model` switch and round launch are verified with the fake `hc` and `pi` stubs (`switch()`'s path is the same code and was already verified). Real Fable availability was checked only with `pi --list-models fable`.
