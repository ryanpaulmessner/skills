# Report: sk-xr6.1, round 2

The coordinator wrote this report. Build t2t5 committed the round (458a7a4) and recorded the five gates, then hit the Antigravity quota (`Individual quota reached`, resets 3:32 PM) before it could write the report.

## Changed
- 458a7a4 (build): the builder model moved from Neon high to `gemini-4-carbon-medium`, and Neon high came out of the `x-house` fallback order. The test fixture was updated to match.
- 83092f8 (coordinator): after that round, Ryan moved builds to Pi with a cheaper Anthropic model. The host default is now `anthropic/claude-sonnet-5-5`. The builder worker is now `harness: {type: pi, model: anthropic/claude-sonnet-5-5}`. The fallback order starts with Pi Sonnet, then Astra, then Opus, matching what the host does. The test fixture's model is only fixture data, so it's unchanged.

## Evidence
At 83092f8:
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `uv run --no-project --with jsonschema --with pyyaml python scripts/check_factory_schema.py`: `factory.yaml + 2 workers validated against OFS 0.2.0, 0 errors`.

`publish` runs all five gates again at the new head.
