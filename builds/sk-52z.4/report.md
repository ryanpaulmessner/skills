# sk-52z.4: compaction and routing in Pi builds

Research note for map sk-52z. Read-only: package source, Pi 1.10.0 docs, `~/.pi/agent/jev-route.sqlite` (opened with `sqlite3 -readonly`), Pi session JSONL and build records. No settings, installs, model calls or docket writes. Analysis scripts are in the session scratchpad and are not kept.

## Answer

| Package | Recommendation | Why, in one line |
|---|---|---|
| pi-jev-compaction 1.0.0 | **Drop** for builds; keep Pi's built-in compaction at its defaults | With no key it never runs. Compaction happened in 7 of about 360 build sessions, and on those 7 a paid key would save about a minute each. |
| @each1024/pi-jev-route 1.0.6 | **Drop** | Builds made 0 `subagent` calls and it has logged 0 routes ever. Its supervisor has made 7,675 "insufficient" decisions with no effect. If `enabledModels` were ever set, it would inject a prompt that contradicts the house rules. |
| pi-jev 0.7.0 (context; sk-52z.2 decides it) | Drop for builds, per this evidence | Builds called `jev_find_skill` 384 times. With no key it returns keyword matches scored P=0.00 (animate, security-audit, …). 314 model turns did nothing but call it, about 15 minutes of model time in total. |

**No comparison run is needed for this decision** (see "Proposed comparison run").

## What each package does

### pi-jev 0.7.0
Source: `~/.pi/agent/npm/node_modules/pi-jev/extensions/index.ts`, `src/*.ts`, `README.md`.
- It always registers three tools in every session's tool list and system prompt: `jev_find_tools`, `jev_find_skill` and `jev_evaluate` (`src/tools.ts`, each with a `promptSnippet`).
- Everything else is opt-in and off unless its environment variable is set: `PI_JEV_AUTO` (one Jev request per prompt for tool and skill routing), `PI_JEV_AUTO_MODEL` (switches model per prompt), `PI_JEV_THINKING`, `PI_JEV_TOOL_GUARD`, `PI_JEV_COMPACT` and `PI_JEV_AGENTS` (`extensions/index.ts:27-64`).
- Per turn, in `before_agent_start`: when auto-model and thinking are off, `autoModel.plan` returns `skipped: "disabled"` and `autoThinking.route` returns early (`src/model-router.ts:198`, `src/thinking.ts:126`). The `tool_call` guard returns immediately when disabled (`src/tool-guard.ts:30`). Its own compactor returns `skipped: "disabled"` unless `PI_JEV_COMPACT` is set (`src/compact.ts`).
- **Neither of the other two packages depends on it.** pi-jev-compaction has no dependencies; its only peer is pi-coding-agent. pi-jev-route depends only on `minimatch` and calls the TypeSafe API itself (`lib/router.ts`). The ticket's premise ("the others depend on it") does not hold: each package can be removed on its own.
- The interactive `pi` shell function sets `PI_JEV_AUTO=1` and reads `TYPESAFE_API_KEY` from the owner's password manager (`whence -f pi`). **Builds skip that function.** `launch.py:1336-1340` runs `hc run … -- env DEVSERVE_OWNER=… pi --model M prompt`, and `env` executes `/usr/bin/pi` directly. So builds run without auto mode, and every observation points to them running without a key.

### pi-jev-compaction 1.0.0
Source: `node_modules/pi-jev-compaction/dist/extension.js` and `README.md`.
- It does nothing per turn. It hooks `session_start` (a one-time toast: either "ready" or "missing key" with setup steps) and `session_before_compact`.
- On compaction with a key, it scores each unpinned tool call and result in two Jev `noul` questions, then keeps, truncates or drops each one. It encodes the summarized region as a "verbatim" summary: user and assistant text are kept, and tool bulk is pruned. Defaults: keepThreshold 0.5, preserveRecentMessages 6, minReductionRatio 0.25.
- With no key (`hasApiKey` false; no `~/.config/pi-jev-compaction/env`), it records `no_key`, shows a fallback toast and returns nothing, so Pi's built-in LLM summary runs. That is the state today.
- It does not change *when* compaction runs. Pi owns the trigger.

### @each1024/pi-jev-route 1.0.6
Source: `node_modules/@each1024/pi-jev-route/index.ts` and `lib/*.ts`.
- **Routing.** It acts only on `subagent` tool calls that carry `{agent, task}` and no `action`. It asks Jev to pick a model from the candidates, and with no key it falls back to `fallbackModel`, a `low` alias or the main model. It never changes the main session's model or thinking level.
- **Candidates.** These come only from `enabledModels` in `~/.pi/agent/settings.json` (`lib/enabled.ts:10-22, 69-85`). That setting is absent, so `scopedCandidates` is empty and both the prompt injection and the `tool_call` hook return early (`index.ts:240-248, 250-260`).
- **Prompt injection (latent).** When candidates exist and a `subagent` tool is loaded, it appends `ROUTING_PROMPT` to the system prompt **every turn** (`lib/copy.ts:8`). The prompt says: "Dispatch independent subagents aggressively… Acceptance is compile success only." That contradicts the house build rules: one writer, real gates, verify-before-claiming. It has never fired: 0 of 390 build system prompts contain it.
- **Supervision.** This is on by default (`DEFAULT_SUPERVISION.enabled: true, mode: 'recover'`, `lib/supervision-policy.ts:3-31`). It hooks `input`, `agent_start`, `message_update`, `tool_execution_*`, `tool_call` and `agent_settled`, polls every 5 s, and writes tasks and events to SQLite. When a judgment says "correct" or "recover", it can `sendMessage(..., {triggerTurn: true, deliverAs: 'steer'})` into the session (`lib/supervision-runtime.ts:436`). With no key, `judgeSupervision` returns `missing_credentials`, which leads to "insufficient" with no side effect (`lib/supervision-judge.ts:40-58`).
- **Browser.** It opens a welcome page on first interactive local use. Builds count as "local interactive": TUI mode, no SSH, no `PI_SUBAGENT`. Onboarding is already marked complete (`plugin_metadata.onboarding-complete = yes`).
- **Local storage.** It stores each session's first prompt as `goal` in `supervision_tasks`. That is local only, but it is prompt text kept outside the session logs.

## Current state on this machine

- `settings.json` packages: house-guard, pi-subagents, pi-jev-eye, pi-jev-compaction, pi-jev-lens, pi-jev and pi-jev-route. There is no `compaction` block, so Pi's defaults apply, and no `enabledModels`. No `PI_JEV_*` or `TYPESAFE_*` variable is set in this shell. `~/.pi/agent/secrets`, `~/.config/pi-jev-compaction` and `~/.config/typesafe/api_key` do not exist; that is from listing, and no contents were read.
- Bifrost, the router behind sk-k9j's "routing overrides `--model`", is not installed: it is not in packages or `~/.pi/agent/extensions`, which holds only the `omarchy` link. The sk-k9j failure mode is gone.
- `~/.pi/agent/jev-route.sqlite` (25 MB plus a 4.2 MB WAL):
  - The `settings` table is empty, so code defaults apply: routing enabled, supervision enabled.
  - `logs` (route decisions) has **0 rows**.
  - `supervision_tasks` has 1,865 rows across 1,400 sessions, all `target=main`, with a sum of interventions of 1 and recoveries of 0.
  - `supervision_events` has 32,564 rows from 2026-11-22 to 2026-12-19. Of these, 7,675 are `missing_credentials` decisions, each followed by "No side effect for insufficient". 92 are `jev_judgment` decisions across 7 sessions between 2026-11-22 and 2026-12-17, made while a key was present, probably in sessions started through the shell function. **One correction was delivered**, on 2026-11-25 in session `a0acd6b5` (cwd `~/dev/music/fe-omarchy`), shown in the session as the one `jev-supervision` custom message.

## Compaction in builds

The method:
1. Map each `builds/*/loop.md` in skills and docket to its `Worktree`, then to `~/.pi/agent/sessions/--<path>--/*.jsonl`. That gives 454 loop records, 436 of them Pi; 360 Pi builds have sessions, which is 386 session files.
2. Scan all 909 session files on the machine for `type: "compaction"` entries.

Caveat: worktree names are sometimes reused, so a session folder can hold more than one build.

| Fact | Count |
|---|---|
| Compaction entries in all 909 Pi sessions | **8** |
| …built-in Pi summary, all in docket builds on `openai-codex/gpt-6.3-astra` (272k window) | 7 |
| …pi-jev-compaction (`bb-init`, 2026-10-18, key present then) | 1 |
| Compactions on 1M-window models (Haiku 5.5, Opus 5.5, Gemini 4 Neon) | 0. The largest build context was 576k (docket-sh3.7, Haiku, 447 turns), still below Pi's ~984k trigger. |
| `stopReason: length` or real context-overflow errors in build sessions | 0. The 11 sessions that ended on an error ended on quota, auth or socket errors: 48 Gemini 429s, 12 expired tokens, 10 Codex usage-limit errors, 9 Ultra allowance errors. |
| gpt-6.3-astra build loops | 291; 7 compacted (about 2.4%) |
| Starting context at the first turn (all Pi builds) | median 16.6k, range 13.0k–30.6k |
| Peak context per build | <50k: 24, <100k: 168, <150k: 87, <200k: 45, ≥200k: 36 |

The trigger matches Pi's documented default: `contextTokens > contextWindow − reserveTokens` (16,384), with `keepRecentTokens` 20,000 (`/usr/lib/pi-coding-agent/docs/compaction.md`, `docs/settings.md:76-78`). For gpt-6.3-astra that is 272,000 − 16,384 = 255,616, and the recorded `tokensBefore` values are 255,663–261,574.

The 8 compactions:

| Build (worktree) | Ticket | tokensBefore | Summary call (s) | Turns before / after | Context after | Re-reads after (of pre-compaction files) | Report files |
|---|---|---|---|---|---|---|---|
| bb-init (Jev) | beads-board, 2026-10 | 262,636 | 0.5 (Jev: 5 requests, 474 ms; dropped 215 of 218 calls, 598k → 31k chars) | 186 / 9 | 61k | 1 of 2 | n/a |
| docket-split | docket-dnc.37.3 r2 | 261,574 | 46 | 184 / 119 | 40k | 54 of 87 | 7 reports, 4 briefs |
| docket-steps | docket-ghb | 258,085 | 49 | 222 / 55 | 41k | 25 of 37 | 5 |
| docket-roles | docket-dnc.43 | 255,663 | 52 | 176 / 7 | 43k | 0 of 1 | 2 |
| docket-colours | docket-jei | 255,888 | 71 | 201 / 174 | 41k | 36 of 68 | 1 |
| docket-fargo | docket-4bo.16 r2 | 258,090 | 78 | 256 / 228 | 41k | 109 of 143 | 5 |
| docket-farlayout | docket-21m | 255,901 | 50 | 257 / 60 | 43k | 6 of 12 | 4 |
| docket-farvisual | docket-v2q.5 | 255,964 | 42 | 335 / 8 | 42k | 1 of 2 | 1 |

**What is lost.**
- The built-in summaries are structured: Goal, Constraints & Preferences, Progress (Done, In Progress, Blocked), Key Decisions, Next Steps. They run 10–17k characters. The docket-4bo.16 one keeps the worktree, branch, report path, resource limits, the no-push rule and the coordinator terminal.
- What goes is the file contents read earlier. In the four long post-compaction runs, 53–76% of reads were of files already read before compaction (36/68, 109/143, 54/87, 25/37). Inside the pre-compaction segment, the repeat rates were 17–45%.
- So compaction costs re-reads. None of the builds lost the goal; each went on to write its report.

**Do reports or fix rounds suffer?**
- The compacted builds have more report files: mean 2.75 versus 1.31 for the uncompacted ones; 2 of the 4 mapped builds have more than one report, against 26% of the rest. But they are also the longest builds, with a median of 359 assistant turns against 65.
- The 77 uncompacted builds that peaked above 150k average 1.60 reports.
- `Fix rounds:` reads 0 in all four mapped records even where report-r2…r5 exist, so that field undercounts for docket-era records.
- Conclusion: there is no evidence that compaction caused extra rounds. Size and difficulty explain both.

**What a paid key would buy.** It would replace a 42–78 s summary call with about 0.5 s, in about 2% of gpt-6.3-astra builds and in no 1M-window builds. That is at most about 1 minute on a build that already runs 40–130 minutes. The one Jev sample pruned 99% of tool calls; whether that loses more than Pi's summary could not be judged from one run of 9 turns. Paying for TypeSafe is not justified on speed. sk-52z.5 owns the key question across all packages.

**Context size and turn speed.** I checked whether compacting earlier on 1M models would speed builds up. Median turn time hardly moves with context size, because prefixes are cached:

| Model | 0–100k | 100–200k | 200–300k | 300–400k | 400–500k | 500k+ |
|---|---|---|---|---|---|---|
| Haiku 5.5 | 2.6 s | 3.2 s | 3.3 s | 3.1 s | 3.6 s | 2.7 s |
| gpt-6.3-astra | 5.2 s | 6.3 s | 7.0 s | — | — | — |

An earlier `compaction.modelOverrides` trigger would add a summary call (about 50 s) and re-reads to save under 1 s a turn. That is not a lever worth pursuing.

## Routing in builds

- **Main model per turn: nothing changes it.**
  - pi-jev auto-model is off in builds: `PI_JEV_AUTO_MODEL` is never set, not even by the shell function.
  - pi-jev-route never touches the main model.
  - Bifrost is gone.
  - Across the 360 Pi builds, 4 sessions hold more than one model and there is **1 mid-session model switch**: docket-uh3, `gemini-4-neon` → `gpt-6.3-astra`, during a period of Gemini 429s. That is consistent with dispatch's own fallback (`launch.py` `switch_live_model`), not with an extension.
  - The `--model` that `launch.py` passes is what runs.
- **Subagent routing: never exercised.**
  - 0 `subagent` tool calls in all build sessions, out of about 41k tool calls (bash 16.7k, read 12.4k, edit 7.2k, write 1.1k, `recall` 1.1k, `jev_find_skill` 384).
  - 0 rows in the route `logs`.
  - 0 build system prompts carrying `ROUTING_PROMPT`.
- **Jev auto mode in builds:** 1 `jev-auto` message, in sk-fol.2 (`sk-orient`), a build apparently started through the shell function. The other 99 `jev-auto` messages are in non-build sessions.
- **Skill discovery (pi-jev):**
  - 384 `jev_find_skill` calls in builds. The latency of the tool itself is negligible: 16 s in total.
  - 314 assistant turns did nothing but call it, totalling 898 s of model time.
  - Every result in a build has P=0.00, the keyword fallback, and often ranks off-topic skills first: verify-before-claiming 64, tdd 60, diagnosing-bugs 33, improve-animations 26, animate 23, writing-for-agents 21, security-audit 20.
  - 34 calls failed schema validation (`query: missing`).
  - 5 off-topic skill files were then read (security-audit 4, animate 1).
  - Non-zero scores appear only in October sessions (form-engine, fm-*, bb-init), when a key was present.

## Pi defaults compared

| Concern | Pi 1.10.0 default | With these packages, today |
|---|---|---|
| When to compact | context > window − 16,384; keep the last 20,000 tokens; an overflow or `length` stop triggers one compact-and-retry (`docs/compaction.md`) | Same: neither package changes the trigger |
| How to summarize | An LLM structured summary with cumulative file tracking; summary requests skip cache writes | Same: pi-jev-compaction falls back with no key, and pi-jev's compactor is disabled. With a key, file-operation tracking would not carry forward, because Pi does not carry file lists from `fromHook` summaries (`docs/compaction.md:204`). |
| Model per turn | The model from `--model` or the default; only the user or an extension changes it | Same |
| Subagent model | Whatever pi-subagents is given | Unchanged in practice: no calls |
| Background activity | None | pi-jev-route supervision polls every 5 s and writes to SQLite |
| Prompt and tool surface | Built-in tools plus skills | + 3 pi-jev tools, + `jev_route_history`, + `/jev-*` commands |

## Recommendation per package

1. **pi-jev-compaction: drop.**
   - It is a no-op today, and its only visible effect is the missing-key toast at every start.
   - Keep Pi's built-in compaction with default settings. No `compaction` block is needed in the tracked settings (dot-9zk).
   - Do not buy a key for it.
2. **pi-jev-route: drop.**
   - Its routing has never run for a build, and builds do not use subagents.
   - Its supervisor has done nothing for builds except write about 30k SQLite rows and keep prompt text locally.
   - It holds a latent prompt that contradicts the house rules and would switch on the moment anyone adds `enabledModels`.
   - If a future build design uses subagents, routing should be decided then (map sk-0kq), not inherited.
3. **pi-jev (sk-52z.2 owns the call):** drop for builds.
   - Its only active surface in builds is `jev_find_skill`, which costs model turns and returns P=0.00 suggestions that are off topic.
   - Pi already lists skill descriptions in the system prompt.
4. Dropping all three costs nothing in quality: none of them changed a build's output in the recorded history, apart from one supervision steer in a non-build session.

## Proposed comparison run

None is needed for this decision. The packages are inert or harmful in builds today, and compaction's cost is bounded by measurement: about 50 s on about 2% of builds.

The before and after for the map comes from sk-52z.1's fixed re-run briefs once the drop lands. If the owner wants a direct check anyway, here is a small one:
- **Run:** re-run 3 past briefs with the current setup and 3 with pi-jev, pi-jev-compaction and pi-jev-route removed. Use the median-length ones from sk-52z.1's set, on the build model those briefs used (gpt-6.3-astra).
- **Measure:** launch-to-report time, the number of `jev_find_skill` turns, and fix rounds.
- **Quota:** 6 build runs on the openai-codex (ChatGPT) subscription. At this history's medians, each is about 65 assistant turns, or about 3–5 M input tokens mostly cache-read. The paying account is not named here; sk-52z.1 names it first.

## Unknowns

- **"sk-sij-era builds that ran out of context"** (ticket text). I found no build that ran out of context. The sk-sij build (Haiku, `sij-round-output`) peaked at 92.5k with 1 report, and no build session has a context-overflow error or a `length` stop. The phrase may mean quota exhaustion: 10 Codex usage-limit errors and 57 Gemini 429 or allowance errors appear in build sessions. Unverified.
- **Whether the herdr server's environment passes `TYPESAFE_API_KEY` to builds.** All build results score P=0.00, so effectively no, but I did not read the environment of a live build.
- **Extension load time** at Pi start for these three packages (TypeScript compiled by jiti or tsx on each start). Not measured, because measuring means starting Pi; that belongs to sk-52z.1 and sk-52z.2.
- **Whether Jev compaction loses more or less than Pi's summary.** There is one sample, from October, in a session of 9 turns.
- **Whether `enabledModels` is set anywhere else**, such as a project `.pi/settings.json` in docket or other repos. `loadPiEnabledModels` reads only the global file, so project files would not activate routing. I did not survey other repos' `.pi/` directories. The untracked `.pi/` in skills was not read.
- **Fix-round counts** in docket-era loop records: `Fix rounds:` reads 0 where report-r2…r7 exist, so I used report-file counts as a proxy.
- **Which packages are loaded in read-only test sessions** (`hc run --bg … --label scratch=1`). I assume they are the same as builds, but did not confirm.
