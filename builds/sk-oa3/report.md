# sk-oa3 — Defer shared plugin installs

**Dotfiles hand-off, not deployed.** Add one line to `agents/dev-root/AGENTS.md` under Environment (the target of `~/dev/AGENTS.md`), not to Claude settings:

> **Claude Code plugins:** If any Claude Code session is open (including parked sessions and your own), defer persistent plugin installs and enables to the owner after all sessions exit; never close sessions or answer another session’s dialog to proceed.

This prevents the overlap rather than muting a consent check. No installer skill found: `rg -i 'claude plugin|enabledPlugins|/plugin install' skills -g '!**/dispatch/**'` returned 0 matches across 632 files; broader plugin hits were examples, provenance, fixtures and review guidance. Dispatch excluded per brief. No repo change or commit. Ticket moved to in_progress; coordinator owns close-out.

## Cause

* Local `/usr/bin/claude --version`: 2.1.337. [Anthropic changelog, 2.1.337](https://code.claude.com/docs/en/changelog.md): “Improved plugins installed by `claude plugin install` in another terminal or by a SessionStart hook: an open session can now load them without `/reload-plugins`”. The owner saw “It was installed while this session was open” in multiple projects (sk-oa3). This is the running session’s activation choice, not an installer confirmation or a Rust server failure.
* Read-only evidence: `~/.claude/plugins/installed_plugins.json` records `rust-analyzer-lsp@claude-plugins-official` 1.0.0, scope `user`, installed and last updated 2026-12-14T15:56:24.802Z. `~/.claude/settings.json:80-81` has its `enabledPlugins` entry `true`. [Scopes](https://code.claude.com/docs/en/plugins.md#understand-install-scopes): “enabled for you in every project on this computer”. [Settings](https://code.claude.com/docs/en/settings.md#when-edits-take-effect): “Claude Code watches your settings files and reloads them when they change”. This explains reach, not which process launched the install or which file event triggers the dialog. Neither record identifies the installer.
* [Shell install docs](https://code.claude.com/docs/en/discover-plugins.md#install-from-your-shell) say “start a new session, or run `/reload-plugins` in a session that's already open.” Those are loading options, not a promise of silence. The version-specific changelog matters here.

## Controls checked

No documented interactive defer/suppress switch found in `claude --help`, `claude plugin --help`, `claude plugin install --help`, [settings reference](https://code.claude.com/docs/en/settings-reference.md#enabledplugins) or [environment variables](https://code.claude.com/docs/en/env-vars.md).

* `--scope user` is default; `project` shares enablement through repo settings; `local` limits it to this user in this repo. Neither narrower scope promises no prompt in affected sessions. `--yes`/`--accept-command` approve marketplace commands only; `--json` changes output. `--config` sets plugin options.
* `enabledPlugins` selects on/off, `pluginConfigs` stores plugin answers, `pluginSuggestionMarketplaces` limits suggestions, `pluginTrustMessage` changes warning copy. Marketplace auto-update controls [new versions](https://code.claude.com/docs/en/plugins/loading.md#when-auto-update-runs), not another terminal’s new install. `CLAUDE_CODE_ENABLE_BACKGROUND_PLUGIN_REFRESH` and `CLAUDE_CODE_SYNC_PLUGIN_INSTALL` target non-interactive runs; `CLAUDE_CODE_PLUGIN_DIR_WATCH` concerns mod code changes.
* `--plugin-dir`/`--plugin-url` load for one new session instead of a persistent install. `--setting-sources`, `--bare` and `--safe-mode` change broader startup behavior, not a targeted remedy for open coordinators. Do not weaken hooks or permissions. “Not now” already requires a human.

## Offline probe and limits

Scratch root `/tmp/sk-oa3.jtrwY28R`, cwd `project`, clean environment (`env -i`, PATH=/usr/bin, HOME under scratch `home`, CLAUDE_CONFIG_DIR under scratch `config`, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 for install/list). `claude auth status` confirmed the isolated config and `loggedIn: false`. Created a [local marketplace](https://code.claude.com/docs/en/plugin-marketplaces.md#create-a-marketplace) with a manifest-only plugin. `claude plugin install empty --marketplace /tmp/sk-oa3.jtrwY28R/market --json` returned `outcome: ok`, `scope: user`; `claude plugin list --json` showed `empty@scratch-only`, `enabled: true`. Scratch `config/settings.json:11` and `config/plugins/installed_plugins.json:6` reproduced the true entry and user record. No credentials copied; no real settings, plugins or parked terminals changed. No hc terminals started.

**Unverified:** no signed-in interactive reproduction, timing, scope-by-scope prompt behavior, effect of enable alone, or live before/after proof. No login per t75. If needed, the one owner step is browser sign-in with:

```sh
cd /tmp/sk-oa3.jtrwY28R/project && env -i PATH=/usr/bin HOME=/tmp/sk-oa3.jtrwY28R/home CLAUDE_CONFIG_DIR=/tmp/sk-oa3.jtrwY28R/config TERM=xterm-256color claude auth login
```

Then a follow-up tester can open an isolated session, install a **new** inert plugin in the same isolated config from another shell, observe the choice, and compare installing before launch. Login alone is not a test.

## Recommendation

Neither go-state.py nor orient should infer a dialog from `unreachable`. If surfacing blockers, have orient show only active, non-parked unreachable coordinators using docket’s status once parking is available. No terminal inspection or automatic responses. Leave the three intentionally parked projects alone.

## Review and gates

`88af1fb7966c221837c4541ff8b7aa72f90d1299...HEAD` empty (same SHA); no code diff to review. Report review in-session:

* Standards: no unrelated skill or shared config edits. No findings.
* Spec: exact rule and destination supplied under no-installer exception. Open: dotfiles adoption and interactive verification above; no claim of rollout.
* Risk: no runtime change. Rule conservatively delays even narrow installs and depends on installer compliance. No new critical/important findings to fix.

`python3 scripts/check.py` in worktree and main: `68 skills, always-on ~2469/2500 tokens, 0 errors`. Main `docket check`: `valid:true`, `errors:[]`, `legacy_skipped:28`; warnings for stale go marks on closed sk-8d0 and sk-9ro.5, left untouched. No browser work.
