# sk-v2t report: out of Anthropic credit, builds switch to cheaper GPT tiers

Complete. Branch `feat/sk-v2t-credit-fallback`, HEAD `196ee6d99333cfd10a445457474c4d50a60a08f1`, base `6aa9fc6`.

## What changed

- **Credit errors count as limits** (`model_fallback.py`). A screen or hc native message containing `credit balance is too low` is now limit evidence. Pi's form of it was read from the installed pi-coding-agent bundle, so no credits were spent. The Anthropic SDK's `APIError.makeMessage` puts the status before the JSON body, and Pi's assistant component adds `Error: `. The result is `Error: 400 {"type":"error","error":{"type":"invalid_request_error","message":"Your credit balance is too low …"},"request_id":"…"}`.
  - That line is about 260 characters, so Pi wraps it on screen. `refusal` used to read only the last screen line. New `wrapped_error` rejoins up to 8 trailing lines, but only when they start at an `Error:` line and join into exactly `Error: NNN {…}`. It refuses when the line before is a quoted example, or when later prose follows the error.
- **One credit error limits the whole provider.** `update()` marks every model of that provider: the factory's entries plus `pi --list-models`, falling back to the factory entries alone if Pi can't list. The marks have `until: null`. Other limit kinds stay per model.
  - `limited.json` keeps its per-model keys, so `go-state.py`, `recheck.py` and `hold-limit` work unchanged.
  - `reset-limit` on any one of those models clears all of that provider's credit marks and leaves other marks alone.
- **Factory** (`factory/factory.yaml` `x-house.models`):
  - `fallback` is now haiku → sonnet → opus → `openai-codex/gpt-6.2-sol`. Astra moved out of the general list, and the relative Anthropic order is unchanged.
  - New `complexSlice.fallback: openai-codex/gpt-6.3-astra`.
  - New `stepUp: {from: gpt-6.2-sol, to: gpt-6.3-astra, atFixRound: 2}`.
  - `house()` requires both new keys. There is only one factory, and `check_factory.py` passes.
- **Complex slices fall back to Astra** (`launch.py`). `choose(..., prefer=)` tries the complex-slice fallback first. `launch_model(complex_slice=True)` passes it, and so does `launch.py fallback` for a build whose `Model policy` is `complex`. If Astra is unlisted or limited, it warns and uses the general list.
- **Sol steps up to Astra** (`launch.py start`, used by `round`). The coordinator chose option A, quoted under Decisions.
  - When the build's current model is Sol, the round that brings `Fix rounds` to 2 runs on Astra. A live build is switched in place with `/model`, like the stuck rule. A stopped build relaunches on Astra.
  - No new `loop.md` field. Later rounds stay on Astra.
  - The three-round stuck rule still applies to everything else and takes priority.
  - If Astra is marked limited, the round stays on Sol and prints a warning.
- **`model show`** prints the new order plus two new lines, `Complex:` and `Step-up:`.
- **`models.md`**:
  - New "GPT tiers" paragraph stating the owner's rule (cheaper first, but not when that costs more rounds), with 6.2-sol replacing 6.1-sol.
  - Luna is a coordinator `--model` choice for chores, not a fallback entry; Terra stays out.
  - Credit error added as limit evidence, with a new "Out of credit" bullet.
  - Complex-slice fallback noted for running builds and new launches; new "Step-up" bullet using the words "second fix round".
  - The no-Anthropic-host bullet keeps the by-hand tier step (Luna → Sol → Astra).

## Decisions

- Coordinator answer (t2j7): "A. A Sol build whose round brings Fix rounds to 2 runs that round on gpt-6.3-astra, switched live the way the stuck rule does it. No new loop.md field. In models.md, word it as 'the second fix round' (not 'same problem')."
- The step-up logs no factory event. The round's stage log plus the `Switch model` note in `loop.md` record it, so `verify-factory-stage-log` needed no change. It still passes.

## Evidence

- Test-first: I ran the new tests against the base code (implementation files stashed). The 9 behaviour tests failed. The 3 tests checking that bad input is refused passed, as they should.
- `test_model_fallback.py` (new):
  - The captured credit screen (wrapped at 96 columns, `/bug` hint, editor rules, `(anthropic) claude-sonnet-5-5` footer): `startup_refusal`, `screen` and `refusal` all return the full error, and every anthropic/* model is marked with `until: null`. The next choice is gpt-6.2-sol; with `prefer` (a complex slice) it is gpt-6.3-astra. One reset clears only the credit marks.
  - Native credit status is recognised without reading the screen.
  - When Pi can't list models, the factory's Anthropic entries are still marked.
  - A wrapped error is refused after an example line or before later prose.
  - When the complex fallback is unavailable, the general list is used.
  - `house()` refuses a `stepUp` without `atFixRound`.
- `test_launch.py` (new):
  - `fallback` on a credit screen marks all three Anthropic models and types `/model openai-codex/gpt-6.2-sol`. After that, `prepare` gives Sol and `prepare --complex` gives Astra.
  - A complex build hitting the credit error switches to Astra.
  - A live Sol build's second fix round types `/model openai-codex/gpt-6.3-astra` before sending, and the loop Model becomes Astra.
  - A Sol build's first fix round stays on Sol.
  - A stopped Sol build's second round runs `hc run … --model openai-codex/gpt-6.3-astra`.
  - While Astra is limited, the round stays on Sol.
  - `model show` prints the new lines.
- Updated fixtures that encoded the old order:
  - `test_launch` agy→Pi fallback now expects 6.2-sol.
  - In the startup-limit test, with haiku limited and opus listed, the build now goes to opus.
  - In `test_harness_question`, 6.2-sol replaces astra.
- `launch.py model show` from the worktree:
  ```
  Default: anthropic/claude-haiku-5-5
  Fallback: anthropic/claude-haiku-5-5, anthropic/claude-sonnet-5-5, anthropic/claude-opus-5-5, openai-codex/gpt-6.2-sol
  Complex: anthropic/claude-opus-5-5, fallback openai-codex/gpt-6.3-astra
  Step-up: openai-codex/gpt-6.2-sol -> openai-codex/gpt-6.3-astra at fix round 2
  ```
- `pi --list-models openai-codex` lists gpt-6.2-sol, gpt-6.3-astra and gpt-6-luna on this host.

## Review (against 6aa9fc6)

- **Standards**
  - Fixed: my first `models.md` edit dropped the by-hand GPT tier step for stuck Luna/Sol builds on hosts without Anthropic. Restored in 075b6e1.
  - Open, minor: `refusal` still has its inline example regex; I added `EXAMPLE` for `wrapped_error` and didn't refactor the existing copies.
- **Spec**
  - Every Touches item and every brief decision is met.
  - Terra is left out, and Luna is not a fallback entry.
  - The Anthropic order while credits last is unchanged (opus moved up only because astra left the list).
- **Risk**
  - Persistence: `limited.json` format is unchanged (per-model keys); a credit error just writes more of them. The `pi --list-models` call runs outside the `limited.lock`.
  - Shared config: `house()` now requires `complexSlice.fallback` and `stepUp`. The only factory has both.
  - Public API: `choose` only gained a keyword argument.
  - Behaviour change: a `--complex` build that hits any limit on Opus, including a plain 429, now goes to Astra. Before, it wrapped around to the start of the general list (haiku). That is my reading of "gpt-6.3-astra for complex slices".
- **Open, not fixed (outside scope):** the stuck rule ignores limits. During a credit outage, a fourth fix round still picks the newest Fable (Anthropic). That turn then fails with the credit error, and `launch.py fallback` moves it to Sol. It recovers, but wastes a round. Suggested follow-up ticket: the stuck round should skip a limited Fable and step up within GPT, or refuse.

## Not verified

- No live run against a real out-of-credit Anthropic account; the screen text comes from Pi's bundled source. Two details are assumed rather than captured: that hc's native status message for this error includes the phrase, and Pi's exact wrap width.
- No fresh test sessions were started; none were needed.

## Remaining work

None for this ticket. The stuck-round-during-outage follow-up is above, for the coordinator to file. Expect a merge with sk-vpo in `start()`/`round`: the `stuck` → `moving` lines near 1354 and 1446.

## Commits

- 5b268b5 feat: credit limits the provider; fallback Sol / complex Astra
- d04d264 feat: Sol step-up; model show
- 6076d0d docs: models.md tier rule
- 075b6e1 docs: keep by-hand tier step
- 196ee6d test: harness-question expects 6.2-sol

## Final gates (HEAD 196ee6d, clean tree)

- `python3 scripts/check.py` → 68 skills, 0 errors
- `python3 .claude/skills/verify-factory-stage-log/check.py` → check: no rule breaks
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → Ran 743 tests, OK
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` → Ran 743 tests, OK
- Recorded with `closeout.py gate sk-v2t --gate 'python3 scripts/check.py' --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'` → `check_gate sk-v2t: ok`, `gates feat/sk-v2t-credit-fallback: ok`

No test sessions were started, so there are no terminals to kill.
