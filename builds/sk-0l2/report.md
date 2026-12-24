# Build report: sk-0l2

## What changed
Merged `origin/main` (`d0b0205`, including `sk-0dz`'s `send_to_build`) into `fix/sk-0l2-fallback-keys` and routed unwrapped Pi slash-command typing through `send_to_build`:

- `skills/dispatch/scripts/launch.py`:
  - Added `slash_keys(command)` to encode single-line Pi slash commands into `hc keys` key names (`space` for spaces, `shift+<lower>` for uppercase letters, literal characters for `[a-z0-9./-]`), refusing unsupported characters (`:`, `+`, `_`, etc.) before typing anything.
  - Added `type_slash(address, command)` to read `hc read --lines 0 <address>`, confirm the Pi editor is empty (refusing with `cannot verify empty Pi editor` if a draft is present between the `────` rules), and run `hc keys <address> -- <keys...> esc enter`.
  - Updated `send_to_build(address, message, *, harness=None)` so non-`agy` (Pi) messages starting with `/` go through `type_slash` while prompts (including the continuation message) stay on `hc send`.
- `skills/dispatch/scripts/test_launch.py`:
  - Updated fake `hc` to handle `hc keys` (validating key names like real `hc keys` and updating the screen on `/model …` and `/bifrost pin` submission) while removing screen-switching from fake `hc send`.
  - Updated existing fallback tests to assert `/model` and `/bifrost pin` use `hc keys` and only the continuation message uses `hc send`.
  - Added tests for refusing a non-empty editor initially, a non-empty editor before the second command, a draft appearing right before `hc keys` (via `SCREEN_SEQ`), unsupported key characters (types nothing), and uppercase letter encoding (`shift+<lower>`).
- `skills/dispatch/models.md`:
  - Updated the in-place Pi model switch paragraph to confirm an empty editor via `hc read --lines 0 <address>` and type `/model <provider/model>` and `/bifrost pin` via `hc keys <address> -- <keys...> esc enter` instead of `hc send`, keeping continuation/review prompts on `hc send`.

## Commits
- `6aa3c0d` — `fix(dispatch): type Pi slash commands via hc keys in send_to_build (sk-0l2)`
- `c6ed096` — `docs(dispatch): use hc keys for manual Pi in-place model switch (sk-0l2)`
- Passing HEAD: `c6ed09659598d79e04e318889a7a731382f17529`

## Evidence

### Scratch Pi session key verification (`t2rt`, stopped with `hc kill t2rt`)
Started read-only interactive Pi (`hc run --bg --label ticket=sk-0l2 --label scratch=1 -- pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) at `t2rt`, probed `hc keys`, and killed `t2rt` afterwards:
- Multi-character argument (`hc keys t2rt "/model"`): rejected (`error: unknown key "/model"`, exit 6).
- Accepted single-character keys verified on screen: `/` (literal `/`), `space` (literal space), `-` (literal `-`, passed after `--`), `.` (literal `.`), lowercase `a`–`z`, digits `0`–`9`.
- Uppercase letters: bare `A` typed lowercase `a`; `shift+a` typed `A`.
- Unsupported punctuation: `:`, `+`, `_` rejected with exit 6 (`unknown key`); `shift+-`, `shift+;`, `shift+=` typed `-`, `;`, `=`. All models currently listed by `pi --list-models` use only `[a-z0-9./-]`.
- Autocomplete & submit: typing `/model google-ai-ultra/gemini-4-neon` opens Pi's autocomplete popup; a bare `enter` only dismissed/accepted autocomplete without submitting. Sending `esc` then `enter` dismissed autocomplete cleanly and switched the model (`gemini-4-neon` ↔ `gemini-4-carbon`) in one `hc keys t2rt -- ... esc enter` call. Sending `esc` when no popup was open (`/bifrost pin`) left the editor text intact.

### TDD RED / GREEN
- **RED**: `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k test_fallback_switches_current_not_launch_model_and_pins_before_continuing` failed with `AssertionError: 2 != 0 : launch: unconfirmed model switch to anthropic/claude-opus-5-5; inspect t9` (reproducing the dot-vu4 failure when `/model` went via `hc send`).
- **GREEN**: `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k fallback -k agy` — `Ran 27 tests in 34.851s — OK`.
- **Full suite (system Python)**: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — `Ran 566 tests in 415.496s — OK`.
- **Not verified**: live `launch.py fallback` against a genuinely rate-limited Pi build (requires an active provider 429; unit tests with fake `hc` + live scratch Pi key-typing verification cover both halves).

## Review findings (against `d0b0205` / `origin/main`)
- **Standards**: Ready. One Minor note: the 3-line `────` empty-editor check in `type_slash` mirrors `model_fallback.py:202-207`, kept in `launch.py` intentionally to stay within allowed file scope. No Python 3.10+ syntax, no stray comments or suppressions.
- **Spec**: Ready. All requirements in `sk-0l2` and the coordinator's `send_to_build` merge instruction are met; no scope creep.
- **Risk**: Ready. `start()` prompts never start with `/`, `agy` builds bypass `type_slash`, unsupported key characters fail before typing, and `esc` before `enter` avoids Pi's `/model` autocomplete swallowing submit.

## Final gates
Recorded at HEAD `c6ed09659598d79e04e318889a7a731382f17529` via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0l2 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```text
check_gate sk-0l2: ok
gates fix/sk-0l2-fallback-keys: ok
```
(`python3 scripts/check.py` individually: `68 skills, always-on ~2469/2500 tokens, 0 errors`.)

## Remaining work
None. Scratch terminal `t2rt` stopped with `hc kill t2rt`; worktree `~/dev/utils/fallback-keys` is clean on `fix/sk-0l2-fallback-keys`.
