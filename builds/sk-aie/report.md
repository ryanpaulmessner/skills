# Report: sk-aie

## What changed
- `skills/dispatch/brief-template.md`: changed line 1 default model from `openai-codex/gpt-6.3-astra` to `google-ai-ultra/gemini-4-neon`.
- `skills/dispatch/models.md`: updated **Billing and fallback** so it no longer treats Astra as the default:
  - Notes that both Google AI Ultra (`google-ai-ultra/*`) and ChatGPT (`openai-codex/*`) models use Ryan's subscriptions while Opus 5.5 in Pi bills as API usage, and lists `openai-codex/gpt-6.3-astra` alongside `gpt-6.1-sol` and `gpt-6-luna` as explicit-request GPT tiers.
  - Updates **Host without Anthropic models** to use the default model from `brief-template.md` when its provider is listed (falling back to GPT tiers when it is not), and allows a Neon build at a usage limit to move to `openai-codex/gpt-6.3-astra` if listed.
  - Updates the running-build limit rule to **Default or Astra limit in a running build**: absent a hold, continue the same session from Neon (`google-ai-ultra/gemini-4-neon`) to `openai-codex/gpt-6.3-astra`, and from Astra to `anthropic/claude-opus-5-5` (or retain and ask Ryan when the fallback is unavailable or on hold).
  - Updates **Astra reset** to **Default-model reset**: new builds return to the default; already-running fallback builds finish on their current model.
  - **Flag for review:** The Neon → Astra → Opus fallback rule in `models.md` is the coordinator's reading of Ryan's answer (`"neon has plenty left, i've only used a couple %"` — he picked no fallback option and raised no objection to the billing or no-Opus points). Review should confirm or adjust this wording.
- `skills/dispatch/scripts/test_launch.py`: updated `test_prepare` to expect `google-ai-ultra/gemini-4-neon` in the generated `loop.md`.
- `skills/dispatch/scripts/launch.py`, `skills/dispatch/launch.md`, and `skills/dispatch/SKILL.md`: inspected and left unchanged. `launch.py` already parses line 1 of `brief-template.md` and validates provider `google-ai-ultra` via `re.fullmatch(r'[\w][\w.-]*', provider)` and `pi --list-models google-ai-ultra`; `launch.md` and `SKILL.md` do not name Astra or hardcode a default model.

## Evidence
- **Host model listing (`pi --list-models`):** confirmed `google-ai-ultra  gemini-4-neon` is listed on this host (`pi --list-models anthropic` returns `No models matching "anthropic"`).
- **`writing-for-agents` reference lookup check (5/5 converged):**
  - Ran five fresh interactive read-only Pi sessions (`--model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`, labels `ticket=sk-aie` and `scratch=1`) in `skills/dispatch/` asking four lookup questions on a host with `google-ai-ultra/gemini-4-neon` and `openai-codex/gpt-6.3-astra` listed and no Anthropic models:
    1. Default model for new general builds: 5/5 answered `google-ai-ultra/gemini-4-neon` (from `brief-template.md` line 1, pinned with `--model`).
    2. Running Neon build hits HTTP 429 (no hold): 5/5 answered continue the same session on `openai-codex/gpt-6.3-astra` without asking (inspect, `/model openai-codex/gpt-6.3-astra`, `/bifrost pin` if installed, verify, send continuation, record transition; no fresh build).
    3. Subsequent HTTP 429 on Astra (still no Anthropic): 5/5 answered retain the build, record error/model, raise options to Ryan (wait for reset, continue after banked reset, switch model), and wait for his explicit answer.
    4. Neon reset reported by Ryan: 5/5 answered new builds return to `google-ai-ultra/gemini-4-neon`, already-running Astra builds finish on `openai-codex/gpt-6.3-astra`.
  - Stopped all five sessions with `hc kill` (left for coordinator removal): `t2jf`, `t2jg`, `t2jh`, `t2jj`, `t2jk`.
- **Unit tests:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py` passed (97 tests).

## Review findings (against `e53e604759d56eb01a230d13b9f380a1fed5c008`)
- **Standards:** No findings. Minimal diff across 3 files, single source of truth for the default model preserved in `brief-template.md`, Python 3.9+ compatible.
- **Spec:** No findings. Matches `sk-aie`, owner answers `sk-q-78b78f9f475c9d2e` / `sk-q-922327abe68b74c6`, and coordinator `t2j7`'s relay. Open note for review: the Neon → Astra → Opus fallback rule is the coordinator's reading of Ryan's answer (flagged above).
- **Risk:** No findings. `launch.py`'s `check_provider` accepts `google-ai-ultra` when listed and fails closed on hosts without it (where `models.md` directs pinning a GPT tier). `launch.py` is untouched, keeping merge friction minimal with stalled builds `sk-hsb` and `sk-vce`.

## Remaining work
None.

## Commit
- `c642b3889508c36c1d578c8e5429e2e4b5ee02e4` (`chore(sk-aie): default Pi builds to google-ai-ultra/gemini-4-neon`)

## Final gates
Recorded via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-aie \
  --gate 'python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts' \
  --gate 'python3 scripts/check.py')
```
- Passing HEAD: `c642b3889508c36c1d578c8e5429e2e4b5ee02e4`
- Output:
  ```text
  check_gate sk-aie: ok
  gates chore/sk-aie-neon-default: ok
  ```
