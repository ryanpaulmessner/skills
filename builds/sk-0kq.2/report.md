# sk-0kq.2 — Model choice, switching and guards per harness

Checked 2026-12-18 on this host: `claude` 2.1.352, `pi` 1.10.0, `agy` 1.6.0, `codex-cli` 0.178.0. `claude` and `codex` run through `~/.local/state/omarchy/agent-accounts/bin/` wrappers (`omarchy-agent-account-exec`).

## claude-code (`claude`)

- **Model at start:** priority is `/model` in the session, then `--model`, then `ANTHROPIC_MODEL`, then settings `model`, then `ANTHROPIC_DEFAULT_MODEL` ([model-config](https://code.claude.com/docs/en/model-config)). `~/.claude/settings.json` has `model: opus`. `--fallback-model` (comma list, retried each turn) is available (`claude --help`) but unused by the house scripts.
- **Switch in place:** yes, between Anthropic models only. Use `/model <alias|name>`, which also **saves it as the default for new sessions**. For this session only, open the `/model` picker and press `s` (same doc).
- **Resume on another model:** `--resume`/`--continue` keep the saved model unless you pass `--model` or set `ANTHROPIC_MODEL` (same doc). `--session-id <uuid>` fixes the session ID at start; `--fork-session` branches it.
- **Guard:** native hooks in `~/.claude/settings.json`, installed by `task claude:hooks` in dotfiles (`~/dev/AGENTS.md`). Names: PreToolUse `Bash` → `block-dangerous-shell.sh`, `block-sensitive-commit.sh`; PreToolUse `Edit|Write|NotebookEdit` → `block-file-write.py`; Stop → `recorded-asks.py`, `stalled-go.py`. The hooks block with exit 2 or a JSON `permissionDecision: deny`. A timed-out PreToolUse hook does **not** block unless `onFailure: "block"` is set ([hooks](https://code.claude.com/docs/en/hooks)). The settings file has three `onFailure` entries.
- **Used today by:** every coordinator, owner-chat, issue-chat and the global coordinator by default (see coordinator-start below). A `--self` build also runs inside the coordinator's Claude session.

## pi (`pi`)

- **Model at start:** `--model <provider/id[:thinking]>` (optionally `--provider`). Without it Pi uses the saved default. `~/.pi/agent/settings.json` has `defaultProvider: openai-codex`, `defaultModel: gpt-6-astra`, and Ctrl+S in the picker saves a default ([models.md](https://app.unpkg.com/@earendil-works/pi-coding-agent@1.5.2/files/docs/models.md)). `pi --list-models` lists anthropic, google-ai-ultra and openai-codex models. `--models` sets the Ctrl+P cycle list.
- **Switch in place:** yes, **across providers**. `/model <provider/model>` or Ctrl+L (picker of providers with usable auth). It applies only to the session; the session records it ([usage.md](https://app.unpkg.com/@earendil-works/pi-coding-agent@1.5.2/files/docs/usage.md), models.md). Dispatch types `/model` with `hc keys` (never `hc send`), then `/bifrost pin` when Bifrost is installed, and checks the exact model on screen (`skills/dispatch/models.md`, `launch.py switch`).
- **Resume on another model:** a resumed session restores its recorded model (models.md). Dispatch resumes with `pi --model <recorded> --session <id>` (`launch.py resume`), and coordinator-start uses `pi --session-id <id>`. The docs don't say whether `--model` overrides the restored model; launch.py assumes it does. A `/model` after resume always works.
- **Guard:** the `pi/house-guard` extension (`~/dev/utils/skills/pi/house-guard/index.ts`). It runs the same `~/.claude/hooks` shell hooks on every `bash` call, fails closed, checks `edit`/`write` through `check-file.py`/`docket-owner.py`, and runs `recorded-asks.py`/`stalled-go.py` at turn end. It is installed for every run by its path in the `packages` list of `~/.pi/agent/settings.json` (`skills/AGENTS.md`, README).
- **Used today by:** builds (the default harness), and coordinators/chats when started with `--agent pi` / `--chat-agent pi`.

## agy (Google Antigravity CLI)

- **Model at start:** `--model <id>` from `agy models` (e.g. `gemini-4-neon-medium`, `claude-opus-5-5-high`; the effort is part of the ID) or `--effort`. Otherwise agy uses the persisted `/model` choice ([CLI reference](https://www.antigravity.google/docs/cli/reference)).
- **Switch in place:** yes, but `/model` "persists across sessions", so it changes the default for every agy session. `/model <model> <prompt>` runs a single prompt on another model (same reference). Models are only agy's own catalogue, so there is no move to a Pi provider. Dispatch never switches agy in place: `launch.py fallback` on an agy build only marks `agy:<model>` in `limited.json` and raises "running agy build … cannot switch harnesses in place".
- **Resume on another model:** `--conversation <id>` (alias `-r`/`--resume`). The docs don't say whether `--model` overrides on resume. Dispatch passes `--model <recorded> --conversation <id>` (`launch.py resume`).
- **Guard:** agy reads hooks from workspace `.agents/hooks.json` and global `~/.gemini/config/hooks.json`. User/workspace hooks **fail open** on errors, so a gate has to exit 0 and print `{"decision":"deny"}` ([hooks](https://antigravity.google/docs/hooks.md)). The house adapter `pi/house-guard/agy-hook.py` runs the same checks under a deadline, allowlists read-only tools, denies unknown tools and always prints valid JSON. `launch.py install_agy_guard` writes it per build worktree (matcher `*`, timeout 30, path added to `.git/info/exclude`) and refuses to launch if the file is tracked, is a symlink, or doesn't read back exactly. The launch is interactive `agy --settings '{"trustedWorkspaces":[tree]}' --model M --dangerously-skip-permissions -i`. No global agy hook is installed, so an agy session started outside launch.py is unguarded.
- **Used today by:** builds only, when the model spec is `agy:<model>` (host default or `--model`).

## codex (`codex`) — installed, not wired in

- **Model at start:** `-m/--model` overrides `~/.codex/config.toml` (`model = "gpt-6-astra"`, effort high), and `-p/--profile` layers a profile on top.
- **Switch in place:** yes. `/model [model] [--reasoning=…]` "for the current session directly". OpenAI models only, or `--oss` local providers.
- **Resume on another model:** `codex resume <id>|--last` "accepts model and sandbox overrides", so `codex resume <id> -m <model>` works ([developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)).
- **Guard:** Codex has its own lifecycle hooks (`/hooks`, per-repo `.codex/hooks.json` with trust state in `~/.codex/config.toml`; only the WoW repos have them). There is **no house-guard adapter for Codex**.
- **Used today by:** no dispatch session type. `analyze-sessions` only reads Codex chats.

## What the house scripts do today

**`skills/dispatch/scripts/coordinator-start`**
- **Choices:** `--agent {claude,pi}` and `--model` for the repo coordinator; `--chat-agent`/`--chat-model` for owner-chat (`--pair`) and issue-chat (`--issue`). The global coordinator takes no agent options ("agent options require a repo"). Every fresh default is `'claude'`, and agy and codex are not accepted.
- **Launch:** `start()` builds `[agent, --model M?]`. Pi gets `--session-id <uuid>` (new or resumed). Claude gets `--resume <id>` or, after probing `claude --session-id --help` through `hc exec`, `--session-id <uuid>`. Labels: `role=…`, `session=<uuid>`, and `session-agent=pi` **only for pi**, so a missing label means claude.
- **Model is not recorded:** a resumed session gets `--model` only if you pass it again. Claude then keeps its saved model and Pi restores its recorded one.
- **Recovery:** resumes the newest coordinator that ended by hang-up or termination, or reopens an idle labelled shell. It starts fresh if `--fresh` is given, if the requested agent differs from `session-agent` ("agent changed"), or if a Pi session has no `session` label. An unknown agent is refused. Cross-harness resume never happens.

**`skills/dispatch/scripts/launch.py`** (builds)
- **Default model:** `model set <provider/model|agy:model>` checks the model against `pi --list-models` or `agy models` and writes `${XDG_STATE_HOME:-~/.local/state}/dispatch/model`, which holds `anthropic/claude-haiku-5-5` here. Without that file the default is line 1 of `brief-template.md` (`google-ai-ultra/gemini-4-neon`). `model show` prints the default and each live build's launch `--model` from argv; later `/model` switches don't show.
- **Model at launch:** `launch_model()` takes the explicit `--model`, otherwise the default, skipping entries marked in `limited.json` for the next unlimited entry in `dispatch/fallback`. That file is absent here, so the built-in order applies: `openai-codex/gpt-6.3-astra`, then `anthropic/claude-opus-5-5` (`model_fallback.py`). `loop.md` records `Harness` and `Model`.
- **Fallback:** checks provider limit evidence. For Pi it switches in place with `/model` + `/bifrost pin` and sends a continuation. For agy it marks the limit only.
- **`restart --model`:** relaunches an untouched build, which is the only harness change (Pi ↔ agy).
- **`resume`:** reopens the recorded harness and model with the session ID it finds on screen (`pi --session` / `agy --conversation`).
- **`--self`:** `go --self` records `Author: coordinator` with no Harness or Model and launches nothing. `prepared()` then refuses `round`/`restart`/`resume`/`fallback` with `coordinator change: no build brief`.

**Doc drift noticed:** `~/dev/AGENTS.md` says "Only pi checks edit and write tools for docket owner records". Claude now has `block-file-write.py` on Edit/Write and agy-hook checks write tools, so that line looks stale.

## Summary table

| Harness | Start-time model | In-place switch | Resume on other model | Guard / install | Session types today |
|---|---|---|---|---|---|
| claude | `--model` > `ANTHROPIC_MODEL` > settings `model` (`opus`) | Yes, `/model` (saves as default; picker `s` = session only); Anthropic models only | `--resume <id> --model X` (documented) | `~/.claude/settings.json` hooks via `task claude:hooks` | coordinators, owner-chat, issue-chat, global; `--self` work |
| pi | `--model provider/id` > settings default (`openai-codex/gpt-6-astra`) | Yes, `/model`, across providers, session-scoped | `--session <id>` restores recorded model; `--model` override assumed by launch.py, undocumented | house-guard extension in `~/.pi/agent/settings.json` `packages` | builds (default), coordinators/chats via `--agent pi` |
| agy | `--model <agy id>` > persisted `/model` | Yes, `/model` but persists globally; agy catalogue only | `--conversation <id> --model X` (override undocumented) | `agy-hook.py` written per worktree to `.agents/hooks.json` by launch.py; none global | builds with `agy:` spec |
| codex | `-m` > `~/.codex/config.toml` (`gpt-6-astra`) | Yes, `/model` (session) | `codex resume <id> -m X` (documented) | none from the house | none |

## What this means for one place to choose harness and model per session type

- **Model choice is already split three ways:** coordinator-start flags with a hard `claude` default, launch.py's host default and fallback files for builds, and each harness's own saved default (`opus`, `gpt-6-astra`, agy's persisted `/model`, codex config). One table keyed by session type, giving harness and model, could replace all three if both scripts read it.
- **That table must carry the guard:**
  - Claude and Pi are guarded globally.
  - agy is guarded only per worktree by launch.py, so a coordinator or chat on agy would need the same `install_agy_guard` (or a global `~/.gemini/config/hooks.json`) before it could be offered.
  - Codex has no house guard at all and shouldn't be selectable until it has one.
- **Record the harness on every session:** coordinator-start should write `session-agent` always, not only for pi, and record the model. A resume can then reapply it with `--model`, which all four CLIs accept on resume.
- **Make "harness changed" a fresh start everywhere:** only Pi switches providers in place, so treat a harness change as a fresh start (as coordinator-start's "agent changed" and launch.py `restart` already do).
- **Don't use `/model` as the switch mechanism:** in Claude and agy it rewrites the global default.
