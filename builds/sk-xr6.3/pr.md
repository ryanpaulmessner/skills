## Summary

Builds now get their model from the factory instead of this desktop's settings. Changing `factory/workers/builder/worker.md` changes the next launch. Nothing else needs editing.

```diff
 launch.py model choice
-  host default file (launch.py model set) → host fallback file → built-in list
+  factory/workers/builder/worker.md harness + model      # today: pi, anthropic/claude-haiku-5-5
+  limited? → factory.yaml x-house.models.fallback          # Haiku → Sonnet → Astra → Opus, skipping limited
+  --complex  → x-house complexSlice (Opus), recorded as Model policy: complex
+  fix round > stuckReview.afterFixRounds (3) → newest Fable from `pi --list-models fable`
+               live Pi build: /model typed and confirmed on screen first
   --model still overrides one launch; limited.json stays per host
 launch.py model set → refuses, points at the worker file
 launch.py model show → builder, source file, fallback order, live pins, ignored old host files
 restart without --model
+  default or complex build: re-selects from the factory
   --model-pinned build: keeps its pin unless limited (sk-7r1's restart_model)
```

- **Builder model:** the factory's builder is now Haiku 5.5, with Haiku first in the fallback list. That records Ryan's decision of 2026-12-18. The old host files are ignored, and `model show` names them so they can be deleted.
- **Errors:** a broken factory refuses every launch with a clear message. That includes a missing `x-house.models` block.
- **Docs:**
  - `models.md` and `launch.md` point at the factory.
  - `brief-template.md` line 1 is renamed to `Agy test-session model:`, because it's no longer a default.

Tickets: sk-xr6.3

## Evidence

Nothing to try by hand: the next build launches on the factory's model.

- **Before:** on 2026-12-18 the model changed three times through `launch.py model set` on this desktop (Neon, Carbon, Sonnet, Haiku). The repo didn't record any of them.
  **After:**
  - `test_builder_model_comes_from_worker_file_on_next_launch`
  - `test_model_flag_overrides_one_launch`
  - `test_limited_builder_falls_back_through_factory_list_skipping_limited`
  - `test_complex_slice_*`
  - stuck review: `test_stuck_review_round_launches_newest_fable`, `test_stuck_round_switches_live_build_to_newest_fable_before_sending`, `test_round_below_three_fix_rounds_keeps_the_live_model`
  - `test_model_set_is_gone_*`
  - `test_old_host_default_and_fallback_files_are_ignored`
  - `test_restart_without_model_uses_factory_builder`
  - `test_house_refuses_factory_without_x_house_models_block`
  - sk-7r1's restart tests, now set through the factory
- **Live:** the `hc get --json` argv of a scratch session on the real factory showed `--model anthropic/claude-haiku-5-5`. On a copy with Sonnet it showed `--model anthropic/claude-sonnet-5-5`.
- **Factory checks:** `check_factory.py` and `check_factory_schema.py`, 0 errors each.
- **Gates:** `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9 (644 OK).
- **Not verified:** a stuck-review round through a real Pi session. It was checked with fake `hc` and `pi`.

## Merge Danger

**Door:** two-way

**Blast Radius:** every build

Every coordinator on this desktop takes its builder model from this repo's factory file. `launch.py model set` stops working, so docket-chat and the other coordinators need to know. A typo in `worker.md` or `factory.yaml` stops every launch until it's fixed. That's intentional.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
