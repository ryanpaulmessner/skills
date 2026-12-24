# sk-52z.2: what each item Pi loads into a build costs and gives

Map: sk-52z (Pi build-session setup, build speed first). Research only. Nothing was installed, removed or reconfigured.

## Bottom line

- **Startup time doesn't make builds faster.** With all items loaded, Pi answers its first RPC call in about 480–570 ms (warm). With only house-guard it takes about 240–260 ms. pi-subagents accounts for about 205 ms of the difference. Every other item is within noise (±15 ms). That is under 0.02% of a 22–98 minute build.
- **The real costs are context and extra turns.**
  - pi-subagents adds about 24.7k characters (≈6k tokens) to every request and has never been called.
  - The keyless jev packages add model turns that produce nothing useful:
    - 314 turns spent only on `jev_find_skill`, whose 3,596 scores are all `P=0.00`.
    - 791 turns spent only on `recall` after jev-lens hid lines using its mock classifier.
    - 3 of the 4 jev-eye blocks were false positives.
- **Builds run without a TypeSafe key.** dispatch starts builds as `env DEVSERVE_OWNER=… pi --model M BRIEF` (`skills/dispatch/scripts/launch.py:1336-1340`). `env` runs `/usr/sbin/pi` directly, so the zsh `pi()` function in the owner's local shell file never runs. That function is what sets `PI_JEV_AUTO=1` and reads the key from the owner's password manager. The logs confirm this:
  - Every `jev_find_skill` score in builds is `P=0.00`.
  - jev-route's supervision recorded 7,717 decisions of `missing_credentials` and only 92 `jev_judgment` decisions, across all sessions.
  - Builds since 2026-12-01 have no `jev-auto` messages.
- **Recommended setup for build sessions:**
  - Remove pi-subagents, pi-jev-route, pi-jev, pi-jev-eye and pi-jev-compaction. The exception is if sk-52z.5 shows a paid key pays for any of them.
  - Exclude the 7 Omarchy skills and superwhisper with a `skills` setting.
  - Keep the Omarchy extension (web_fetch and web_search).
  - Decide pi-jev-lens with an A/B test. If it goes, add `"defaultTools": ["+grep","+find","+ls"]`.
  - Delete the unused pi-web-search copy.
  - Keep house-guard; its cost is per tool call, not at startup.

## Method and evidence

- **Startup timing.** I copied `~/.pi/agent` (without `auth.json`, sessions and `jev-route.sqlite`) into a temporary HOME at `/tmp/claude-1000/s/360064684456/scratchpad/home`, set `TYPESAFE_API_KEY` to unset, and ran `/usr/lib/pi-coding-agent/pi --mode rpc --no-session`. I measured the time from spawn to the `get_state` response. The runs make no model call: with no `auth.json`, Pi reports "No models available". Each variant ran 7–10 times; medians are reported. Two variant sets were used:
  - Each item removed from the full set.
  - Each item added on top of house-guard alone.
- **Context.** A probe extension (`-e …/scratchpad/probe`) dumped `ctx.getSystemPrompt()`, `pi.getAllTools()` (name, description and parameter schema, active or not) and the skill list from the same copied config. Token counts are estimates at characters ÷ 4. The real tokenizer counts are unknown, and JSON schemas usually come out denser than that.
- **Use.** I scanned all 915 session JSONL files under `~/.pi/agent/sessions`.
  - A session counts as a build when its header `cwd` equals a `- Worktree:` path in one of the 463 loop records (`skills/builds/*/loop.md`, `docket/builds/*/loop.md`). Of those records, 386 have no Harness line (pi is the default), 59 say pi and 18 say agy.
  - This matched 390 build sessions, 389 of them since 2026-12-01, covering 358 worktrees.
  - Tool calls were counted from assistant `toolCall` blocks. Turn durations come from the time between an assistant message and the entry before it.
- **Hook cost.** I ran house-guard's per-call checks directly with harmless inputs: `ls -la`, and a write to the scratch directory.
- Scripts used, temporary and may be cleared: `/tmp/claude-1000/s/360064684456/scratchpad/{run.py,variants.py,builds.py,pdist.py,recall.py,attrib.py,hooktime.py,skilltest.py}`.

Startup medians (ms, warm cache, `get_state` response):

| Variant | Median | Note |
|---|---|---|
| full (as installed) | 478 / 568 | Two runs on different batches. |
| guard-only (house-guard, no Omarchy extension, no npm packages) | 236 / 261 / 263 | |
| `-ne` (no extensions at all) | 233 / 240 | |
| guard + pi-subagents | 467 | About +205 ms. |
| guard + pi-jev / eye / compaction / lens / route / omarchy-ext / pi-web-search | 268 / 257 / 264 / 247 / 251 / 253 / 239 | All within noise of guard-only. |
| first run on the fresh copy (cold transpile cache) | 3,661 | Measured once, for the full set only. Per-item cold cost is unknown. |

Fixed context per request, with the full set in the probe (no project files, because the cwd was a scratch directory): system prompt 29,306 characters plus active tool schemas 32,800 characters ≈ 62k characters (≈15.5k tokens). In real build sessions the median system prompt is 42,953 characters, because it adds AGENTS.md project context.

Real Pi gaps to know about:

- Without pi-jev-lens, only `read`, `bash`, `edit` and `write` are active. `grep`, `find` and `ls` are inactive by default (`docs/cli.md:132`; guard-only probe). jev-lens re-registers and activates them.
- `"skills": ["!skills/omarchy*", "!skills/superwhisper"]` in settings removes all 8 symlinked skills without touching Omarchy's symlinks. I verified this in the copy: 78 skills became 70. A `-skills/omarchy` exact path removes only that one skill.

---

## 1. Omarchy extension (`~/.pi/agent/extensions/omarchy` → `/usr/share/omarchy/default/agents/pi`)

| | |
|---|---|
| What it does in a build | Registers `web_fetch` (HTML→Markdown) and `web_search` (Exa's hosted search by default; Tavily, Brave or SearXNG when their environment variables are set), plus a backdrop and a one-line footer that only affect the TUI. Source: `/usr/share/omarchy/default/agents/pi/package.json` and `extensions/*.ts`. |
| Startup cost | ≤15 ms (253 vs 236–263 ms). |
| Context tokens | About 2.5k characters ≈ 640 tokens: 1,980 characters of tool schema plus about 570 characters of tool and rule lines. |
| Used in builds | `web_fetch`: 24 calls in 9 of 390 build sessions (localhost devserve checks, npm and GitHub tarballs, Claude Code docs). `web_search`: 3 calls in 3 sessions. |
| What breaks without it | Builds fall back to `curl` in bash. The rule "use web_fetch instead of curl" disappears with it. |
| Removal risk | Low to medium. It is used occasionally and is cheap. |
| Recommendation | **Keep.** |

## 2. Omarchy skills (7, not 6) and superwhisper, in `~/.pi/agent/skills`

`~/.pi/agent/skills` holds 7 Omarchy links (omarchy, -contribute, -diagnose-crash, -make-app, -make-game, -make-plugin, -make-theme). It also holds `superwhisper` → `/opt/superwhisper/assets/agent-skill/superwhisper`, which the brief didn't list.

| | |
|---|---|
| What it does in a build | Adds skill descriptions to the system prompt. They are for desktop customization, Omarchy apps, games and themes, and dictation. |
| Startup cost | None measurable: 572 vs 568 ms with them excluded. |
| Context tokens | Omarchy: 5,809 characters ≈ 1.45k tokens. superwhisper: 723 characters ≈ 180 tokens. All 389 build sessions since December carry them. |
| Used in builds | 3 references in 390 build sessions: two partial reads of `omarchy/SKILL.md` (2026-12-13 and 2026-12-14) and one `rg` over it in a docket theme build (`docket-selfhost`). They also add noise: keyless `jev_find_skill` recommended `omarchy-make-theme` for "git merge conflicts" and superwhisper for UI tests. |
| What breaks without it | A build that touches Omarchy theming would need the skill path named in its brief. |
| Removal risk | Low. |
| Recommendation | **Change.** Exclude them from builds with `"skills": ["!skills/omarchy*", "!skills/superwhisper"]`. Don't delete the links; Omarchy and superwhisper own them. |

## 3. pi-subagents 0.69.0

| | |
|---|---|
| What it does in a build | Adds the tools `subagent`, `bg_wait` and `subagent_supervisor`, 2 skills (`pi-subagents`, `council-mode`), 6 prompt templates and about 15 `/subagents-*` commands. Source: `~/.pi/agent/npm/node_modules/pi-subagents/package.json`; about 4.8 MB of TypeScript. |
| Startup cost | **About 205 ms**, nearly all of the extension startup cost (guard + subagents 467 vs guard-only 263). It also prints a warning on every start: `Host-provided extension packages must be declared in peerDependencies … not dependencies: typebox. Installed copies can bypass the extension loader and create duplicate runtime modules.` (my probe's stderr; see `docs/packages.md:112-114`). |
| Context tokens | **About 24.7k characters ≈ 6k+ tokens**: tool schemas of 23,634 characters (the `subagent` schema alone is 13.8k plus a 4.9k description) and 840 characters of skill entries plus tool and rule lines. This is the largest single item, about 40% of the fixed prefix. |
| Used in builds | **0 calls of `subagent`, `bg_wait` or `subagent_supervisor` across all 915 sessions**, builds or otherwise. 0 reads of its skills. The system prompt itself says "Do not invoke subagents unless the operator requested delegation". |
| What breaks without it | Nothing seen. pi-jev-route's routing has nothing to route; it only acts on `subagent` calls. |
| Removal risk | None seen. |
| Recommendation | **Remove.** |

## 4. pi-jev 0.7.0

| | |
|---|---|
| What it does in a build | Adds the tools `jev_find_tools`, `jev_find_skill` and `jev_evaluate`, plus hooks on `before_agent_start` (auto-routing and auto-model when `PI_JEV_AUTO` is set), `session_before_compact` (a second compactor) and `tool_call`/`tool_result`. Source: `pi-jev/extensions/index.ts:86-131`. |
| Startup cost | Within noise (268 vs 263 ms). |
| Context tokens | About 2.7k characters ≈ 670 tokens: 2,033 characters of schemas plus 3 tool lines and 3 rule lines. |
| Used in builds | `jev_find_skill`: 384 calls in 301 of 390 build sessions. **All 3,596 scores returned in builds are `P=0.00`**, meaning keyless or mock, and recommendations are often wrong ("tdd code-review Rust build configuration" → `animate`). 34 calls failed validation (`task` passed instead of `query`). 314 turns contained only `jev_find_skill`: median 2.4 s and 0.25 h of model time in total, about 2.3 s per build plus tokens. `jev_find_tools`: 5 calls. `jev_evaluate`: 0. `jev-auto` messages in builds since December: 0, because `PI_JEV_AUTO` isn't set there. |
| What breaks without it | Nothing seen. Builds read skills by name from the brief. The most-read skills are code-review, verify-before-claiming, tdd, flow and tickets. |
| Removal risk | Low while keyless. Its value with a key is **unknown** (sk-52z.5). |
| Recommendation | **Remove from builds**, unless sk-52z.5 measures a gain with a paid key. |

## 5. @bismawy/pi-jev-eye 0.2.1

| | |
|---|---|
| What it does in a build | `tool_call`: blocks bash commands that match a destructive-pattern list. It also has a diff gate through Jev, OpenRouter or Cloudflare, but that needs a key and never appeared in builds. `message_end`: a TUI warning if the model claims "done" without a test run. `session_start`: a Cloudflare model fetch only when a Cloudflare key is configured. Source: `@bismawy/pi-jev-eye/extensions/index.ts:33-48, 161-240, 317-335`. It writes `~/.pi/agent/pi-jev-eye/usage.json`. |
| Startup cost | Within noise (257 ms). |
| Context tokens | 0 per request. It injects a turn contract only on "review" prompts: 1 time in all sessions, 0 in builds. |
| Used in builds | 4 blocks, and **3 look like false positives**: an `rg` plus a `python3` heredoc check; a scoped `/usr/bin/rm -f` of 4 evidence PNGs before `cargo test`; a test loop that only quoted dangerous strings. The fourth, `rm -rf ~/.local/share/docket/records`, is also refused by house-guard's `docket-owner.py`. Each false block costs a retry turn. |
| What breaks without it | Nothing seen. house-guard already enforces the house rules for destructive shell commands and owner records. |
| Removal risk | Low. |
| Recommendation | **Remove** from builds. |

## 6. pi-jev-compaction 1.0.0

| | |
|---|---|
| What it does in a build | Hooks `session_before_compact` to replace Pi's LLM summary with Jev keep/drop/truncate decisions. Without a key it falls back to Pi's built-in summary. Source: `pi-jev-compaction/src/extension.ts:195`. pi-jev also hooks the same event. |
| Startup cost | Within noise (264 ms). |
| Context tokens | 0. |
| Used in builds | **0 Jev compactions in builds**. There were 4 compactions in builds, all Pi's built-in. Across all sessions: 1 Jev compaction (2026-10-18, interactive, with a key: 598k → 31k characters in 474 ms) and 7 built-in. |
| What breaks without it | Nothing in builds. Pi's built-in compaction is what has been running. |
| Removal risk | None while keyless. Its value with a key is **unknown** and belongs to sk-52z.4 and sk-52z.5. |
| Recommendation | **Remove** for now. Revisit in sk-52z.4 and sk-52z.5. |

## 7. pi-jev-lens 0.5.2 (and its core `jev-lens`)

| | |
|---|---|
| What it does in a build | Replaces `read`, `bash`, `grep`, `find` and `ls` with wrappers that shrink large results to an "outline", "relevant" or "sample" view and keep the full text recallable through a new `recall` tool. Without a key it uses a mock classifier (`jev-lens/dist/lens.js:49-52`). It also activates `grep`, `find` and `ls`, which are otherwise inactive. |
| Startup cost | Within noise (247 ms). |
| Context tokens | About 2.7k characters ≈ 680 tokens of schema beyond the built-in read and bash: `recall` about 620 characters, plus `grep`/`find`/`ls` about 2.1k characters. It **saves** tokens on large results: in builds, 1,681 results were shrunk to 53,743 of 290,621 lines (18% shown). |
| Used in builds | 1,681 shrunk results across 341 sessions. 1,074 `recall` calls in 296 sessions, which is 64 recalls per 100 shrunk results. 791 turns contained only `recall`: median 3.3 s and 0.91 h of model time, about 8 s per build. `grep` 315, `ls` 49 and `find` 45 calls depend on it being loaded. |
| What breaks without it | `grep`, `find` and `ls` disappear unless `defaultTools` adds them. Large outputs reach the model in full. |
| Removal risk | Medium. The net speed effect is **unknown**: fewer input tokens on later turns against about 2 extra recall turns per build. |
| Recommendation | **Change: decide by A/B** on the baseline briefs (sk-52z.1 and sk-52z.4). If removed, set `"defaultTools": ["+grep","+find","+ls"]`. |

## 8. @each1024/pi-jev-route 1.0.6

| | |
|---|---|
| What it does in a build | Chooses a model with Jev when a `subagent` call is dispatched (`index.ts:212-218`). It also runs a "supervision" runtime that records every tool start and end to `~/.pi/agent/jev-route.sqlite` (`lib/supervision-runtime.ts:755`). When models are configured, it appends a routing prompt that says "Dispatch independent subagents aggressively… Acceptance is compile success only" (`lib/copy.ts:8`), which conflicts with the house rules. |
| Startup cost | Within noise (251 ms). |
| Context tokens | About 770 characters ≈ 190 tokens (`jev_route_history`, `jev_supervision_status`). The routing prompt was injected in 0 sessions, because no models are configured and the settings table is empty. |
| Used in builds | 0 `subagent` calls, so routing never ran. 0 calls of its tools. Supervision database since 2026-11-22: 32,834 events across 778 sessions, and 7,717 of 7,813 decisions are `missing_credentials` with "No side effect". The database is 25 MB plus a 4.2 MB WAL. One supervision reminder in all sessions (interactive, 2026-11-25). |
| What breaks without it | Nothing seen. |
| Removal risk | None seen. |
| Recommendation | **Remove.** |

## 9. pi-web-search 1.7.0 (in `~/.pi/agent/npm/node_modules`, not in `packages`)

| | |
|---|---|
| Does it load? | **No.** It isn't in `settings.json` `packages` or in an auto-discovered extensions folder. The full-set probe has no `url_context` tool, and `web_search` comes from the Omarchy extension. It is still a dependency in `~/.pi/agent/npm/package.json`, so an `npm install` there keeps it on disk. |
| Startup cost and context tokens | 0 today. If it were added, startup is within noise (239 ms) and it adds `web_search` and `url_context`, which would collide with Omarchy's `web_search`. |
| Used | `url_context`: 2 calls, both 2026-10-20. Last seen in any session on 2026-11-01. 0 in builds. |
| Recommendation | **Remove** the leftover install and its `package.json` entry (dotfiles dot-wzh). |

## 10. house-guard (`~/dev/utils/skills/pi/house-guard`), cost only; it is not a removal candidate

| | |
|---|---|
| Startup cost | About 0–30 ms (guard-only 236–263 vs `-ne` 233–240). |
| Context tokens | 0. It registers no tools or prompt text. |
| Per-call cost (run directly) | Each `bash` call runs three synchronous checks: `block-dangerous-shell.sh` (48 ms), `block-sensitive-commit.sh` (6 ms) and `docket-owner.py` through `check-file.py` (24 ms), about **78 ms per call**. Each `edit` or `write` runs `docket-owner.py` (about 32 ms). Builds average about 44 bash calls and 21 edit or write calls (17,035 and 8,317 over 390 sessions), about **4 s per build**. |
| Stop hooks | `recorded-asks.py` and `stalled-go.py` run when each agent turn settles, with timeouts of 5 s and 15 s. **Not measured**: they query docket and keep a notice state, so I didn't run them under the read-only limit. |

---

## Unknowns

- Exact token counts per provider. Everything above is characters ÷ 4.
- Whether removing jev-lens speeds builds up or slows them down overall. That needs the A/B.
- What pi-jev, jev-lens, jev-compaction or jev-eye give **with** a TypeSafe key in builds. Builds have never had one.
- Per-item cold-start cost. Only the whole set was measured cold: 3.66 s once on a fresh copy.
- Stop-hook time per settle.
- The CPU and disk cost of jev-route's per-tool supervision writes. I believe it is small, but it wasn't measured.
- Startup with real auth and the model catalog refresh. The probe had no `auth.json`.
- About 99 of the 457 loop-record worktrees had no matching Pi session. They are agy builds, pruned sessions, or worktrees that were renamed or reused. Counts above cover only the 390 matched sessions.
- Whether the hc server environment ever carries `TYPESAFE_API_KEY`. All build evidence says no, but I didn't inspect hc's environment.

## Sources

- Config: `~/.pi/agent/settings.json`, `~/.pi/agent/npm/package.json`, the owner's local shell file (the `pi()` function), `/usr/sbin/pi`.
- Launch command: `~/dev/utils/skills/skills/dispatch/scripts/launch.py:1330-1340`.
- Pi docs: `/usr/lib/pi-coding-agent/docs/{cli.md,settings.md,packages.md,extensions.md,rpc-commands.md,environment-variables.md}` (Pi 1.10.0, package `pi-coding-agent 1.10.0-1`).
- Package sources: `~/.pi/agent/npm/node_modules/{pi-subagents,pi-jev,@bismawy/pi-jev-eye,pi-jev-compaction,pi-jev-lens,jev-lens,@each1024/pi-jev-route,pi-web-search}`, `/usr/share/omarchy/default/agents/pi/`.
- Session logs: `~/.pi/agent/sessions/*/*.jsonl` (915 files). Route database (read-only queries): `~/.pi/agent/jev-route.sqlite`.
- Build records: `~/dev/utils/skills/builds/*/loop.md`, `~/dev/utils/docket/builds/*/loop.md`.
- house-guard: `~/dev/utils/skills/pi/house-guard/index.ts`, `~/.claude/hooks/`.
