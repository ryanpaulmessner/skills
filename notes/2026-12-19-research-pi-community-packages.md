# Pi community packages and the Jev family (research, 2026-12-19)

Question: which Pi packages the community has settled on, what it thinks of the TypeSafe Jev packages we load, and what we lack. All sources were read on 2026-12-19 unless another date is given. Download counts are monthly. "npm API" means `https://api.npmjs.org/downloads/point/last-month/<pkg>`, window 2026-11-19 to 2026-12-18.

## Summary table

| Package (our pin → latest) | Maintainer | Monthly downloads | Repo signal | Needs key | Community view | Recommendation |
|---|---|---|---|---|---|---|
| pi-subagents (0.69.0 → 0.90.0) | nicobailon (npm: nicopreme), single author | 790.9K (pi.dev) | 4.4k stars, 7 open issues | no | The most-cited Pi package; #5 on pi.dev; in every list | Drop from builds (we never call it). If kept anywhere, move to ≥0.90.0, which clears the typebox warning |
| pi-jev (0.7.0 → 0.8.0) | theooliveira, single author | 933 (npm API) | 75 stars, 4 open issues | yes (fails closed without one) | No independent discussion found | Drop from builds. Try in interactive sessions only |
| @bismawy/pi-jev-eye (0.2.1) | bismawy, single author | unknown (npm 404 today) | 1 star, 0 forks | for the semantic layer | None | Drop (owner has already decided) |
| pi-jev-compaction (1.0.0) | each1024, single author | 2,169 (npm API) | repo 404 today | yes | None independent; many forks of the same idea | Drop from builds. Try in coordinator sessions with a key |
| pi-jev-lens (0.5.2) | dizk, single author | 228 (npm API) | 1 star, 1 fork | yes (mock classifier without one) | None | Drop from builds. Try in interactive sessions |
| @each1024/pi-jev-route (1.0.6 → 1.0.8) | each1024, single author | 342 (npm API) | — | yes | None | Drop; it only routes pi-subagents calls and pins pi-subagents@0.69.0 |

None of the Jev packages is first-party: neither the Pi team (earendil-works) nor TypeSafe publishes them. TypeSafe's docs list no Pi integration ([docs.typesafe.ai/llms.txt](https://docs.typesafe.ai/llms.txt)).

## Cause of the launch warning (found while checking pi-subagents)

- Our installed pi-subagents 0.69.0 lists `"typebox": "1.1.38"` under `dependencies` (local `~/.pi/agent/npm/node_modules/pi-subagents/package.json`). That is the line Pi's loader warns about.
- Latest 0.90.0 (published 2026-11-22) moves it to `peerDependencies: { "typebox": "*" }` ([registry.npmjs.org/pi-subagents/latest](https://registry.npmjs.org/pi-subagents/latest); [pi.dev/packages/pi-subagents](https://pi.dev/packages/pi-subagents)).
- We are held on 0.69.0 because pi-jev-route requires "the `pi-subagents@0.69.0` package installed" ([pi.dev/packages/@each1024/pi-jev-route](https://pi.dev/packages/@each1024/pi-jev-route)).
- For a clean launch, either remove pi-subagents and pi-jev-route together, or remove pi-jev-route and upgrade pi-subagents to ≥0.90.0.

## Per-package notes

**pi-subagents.** "Delegating tasks to subagents with chains, parallel execution, and TUI clarification" ([npm registry](https://registry.npmjs.org/pi-subagents)). 4.4k stars, 894 forks, 7 open issues ([GitHub](https://github.com/nicobailon/pi-subagents)). Ranked #5 on pi.dev by downloads ([pi.dev/packages](https://pi.dev/packages)). Composio's top-10 list says it "restores sub-agent delegation" ([composio.dev, 2026-08-17](https://composio.dev/blog/top-pi-extensions)). Pi deliberately leaves subagents out of the core ("skips features like sub-agents and plan mode", [Pi README](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/README.md)). I found no sign that Pi 1.10 added them ([1.10.0 notes](https://pi.dev/changelog/releases/1.10.0)). It is popular and well maintained, but our builds never call it, so it adds no value there.

**pi-jev.** "Semantic tool routing and typed System One decisions" via TypeSafe Jev; 8 versions from 2026-09-17 to 0.8.0 on 2026-10-29 ([npm registry](https://registry.npmjs.org/pi-jev)). The README says that without Jev, tool routing fails closed and keyword fallbacks report zero confidence. `jev_find_skill` relies on Jev ([GitHub](https://github.com/TheoOliveira/pi-jev)). That matches our finding that the skill-finder gave wrong suggestions without a key. Open issues include "0.8.0 generates invalid System One question IDs and overwrites duplicate candidates" (2026-12-16) and "skill shortlist is CJK-blind" (2026-12-03) ([issues](https://github.com/TheoOliveira/pi-jev/issues)). The npm name is contested: forks such as @leftytennis/pi-jev and @riposta/pi-jev exist, and one fork's README claims the unscoped name belongs to an unrelated project (search snippets of pi.dev pages, 2026-12-19; provenance unclear). The repo has no benchmarks.

**@bismawy/pi-jev-eye.** The registry and the pi.dev detail page both return 404 today, which suggests the package was unpublished or renamed (unconfirmed). Search snippets show versions 0.1.14 to 0.5.1, and we run 0.2.1. GitHub has 1 star, 0 forks and 88 commits ([GitHub](https://github.com/bismawy/pi-jev-eye)). It has three layers: a regex block layer (`rm -rf /`, force-push to main, secrets), which overlaps house-guard; a done-check warning; and a semantic diff gate that blocks at p ≥ 0.85. The semantic gate runs only in opt-in folders, is capped at 20 requests per session, and is driven by keybindings (Ctrl+Alt+E, Ctrl+Alt+U). In short, it was built for interactive use. The README describes no way to handle false positives.

**pi-jev-compaction.** Replaces Pi's summary compaction with Jev keep/drop/truncate decisions. 1.0.0 was published 2026-09-18 and nothing has been released since ([npm registry](https://registry.npmjs.org/pi-jev-compaction)). It does not trigger compaction. It handles only `session_before_compact`, and falls back to the built-in summary when there is no key or an error occurs. Pi compacts when `contextTokens > contextWindow − reserveTokens` (16384 by default) or on overflow ([Pi compaction docs](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/compaction.md)). A short build never reaches that threshold, which explains why we saw it never compact. The GitHub repo returns 404 today. At least five rival Jev compaction packages exist (fast-jev-compaction-pi, pi-fast-jev-compaction, @dereknex/…, @narumitw/pi-typesafe-compact, @alexlikevibe/pi-jev). One of them warns against loading two compaction hooks at once (search snippets of pi.dev pages, 2026-12-19). Their savings figures are self-reported and come from small or synthetic sessions.

**pi-jev-lens.** Compresses tool results of about 1,200 tokens or more into an outline, a relevant slice or a head/tail view. The full text stays available through `recall` ([pi.dev/packages/pi-jev-lens](https://pi.dev/packages/pi-jev-lens)). The author's own figures:
- 79% fewer large-result tokens on 500 SWE-rebench trajectories, offline.
- 31% fewer in the author's own Pi sessions.
- In live end-to-end runs (3 each), cost fell 8% with the same pass rate.
- 2 of 26 later edits missed their target.

Without a key it uses a deterministic mock classifier. GitHub has 1 star and 1 fork ([GitHub](https://github.com/dizk/jev-lens)).

**@each1024/pi-jev-route.** Picks a model for pi-subagents dispatch only. It never changes the main session ([pi.dev](https://pi.dev/packages/@each1024/pi-jev-route)). It publishes no benchmarks, and it requires pi-subagents@0.69.0. With no subagent calls there is nothing to route, which matches what we saw.

## Where Jev claims to help

TypeSafe describes Jev as a "System One" model that returns typed decisions (choice, score, noul). It is "not a drop-in replacement for the LLM behind Claude Code". TypeSafe names good fits as routing to fixed destinations, rubric scoring, and guardrails, and publishes no latency or price figures for coding agents ([docs.typesafe.ai/introduction/coding-agents](https://docs.typesafe.ai/introduction/coding-agents)). Its cookbooks include "Skill suggestion", "Tool-call safety gate" (24 labelled calls) and "Parallel questions" (12.2× cost and 11.8× speed gain from batching questions) ([llms.txt](https://docs.typesafe.ai/llms.txt)). TypeSafe publishes nothing on Pi, compaction or tool-output compression. LiteLLM's write-up on Jev compaction (2026-09-18) reports no measurements. It says gains come in long conversations whose old tool results no longer matter, and that "enabling compaction doesn't guarantee smaller requests" ([docs.litellm.ai](https://docs.litellm.ai/blog/typesafe-jev-compaction)). I found no independent user reports on Reddit, HN or GitHub of real gains for any Jev Pi package.

| Package | Intended session | Builds (short, no key, rarely compact) | Coordinator (long, many short turns) | Owner interactive (has key) |
|---|---|---|---|---|
| pi-jev-compaction | Long sessions that compact | Never fires | The only layer where it can act; unmeasured | Can act if the session compacts |
| pi-jev-lens | Sessions with large file, test or log output | Author measured −8% cost; we saw extra recall turns | Output is mostly small CLI text, so little to shrink | Best fit; author's own sessions saved 31% |
| pi-jev (routing, skill-finder) | Many tools or skills, key present | Fails closed without a key | No evidence | Plausible fit for skill suggestion (matches a TypeSafe cookbook); 0.8.0 has an open ID bug |
| pi-jev-route | Heavy subagent use | Nothing to route | Nothing to route unless we adopt subagents | Same |
| pi-jev-eye | Interactive supervision, opt-in folders | False positives block unattended work | Overlaps house-guard | Interactive by design; owner is removing it |

## Packages we lack (top of [pi.dev/packages](https://pi.dev/packages) by downloads, plus Composio's list)

1. **context-mode** (345.7K/mo, mksglu, ELv2): runs tool output in a sandbox, keeps the full output in SQLite and returns only the slice the agent asks for. The author's bench reports a 99.4% median reduction ([pi.dev](https://pi.dev/packages/context-mode)). It does the same job as jev-lens, needs no key, and has far more users. Requires Node ≥24.15.
2. **pi-lens** (115K/mo, apmantza): runs LSP, linters, type checks and formatters after each edit, and can block edits to files the agent has not read ([pi.dev](https://pi.dev/packages/pi-lens)). Of these, the best fit for unattended builds.
3. **@juicesharp/rpiv-todo** (121.3K/mo): a todo tool whose list survives compaction ([pi.dev](https://pi.dev/packages/@juicesharp/rpiv-todo)). Useful for coordinator or interactive sessions.
4. **billion-context** (3.1M/mo, #1): a proxy that compresses history and works with many agents, not only Pi ([pi.dev](https://pi.dev/packages/billion-context)). Its claims are the author's own. It is a heavy, invasive layer.
5. **@plannotator/pi-extension** (106K/mo): plan review UI. Interactive only.
6. **@juicesharp/rpiv-ask-user-question** (229.4K/mo): structured questions to the user. Not for unattended builds, where we already use `hc send`.
7. **pi-sleep-agent** (1.4M/mo): agent memory "sleep cycle". Not researched in depth.

Redundant for us:
- **pi-web-access** (750K/mo, the same author as pi-subagents) overlaps the Omarchy web_fetch/web_search.
- **pi-mcp-adapter** (2.6M/mo) is superseded by native MCP, built in since Pi 0.99 / 1.0 ([pi.dev 0.99.0](https://pi.dev/changelog/releases/0.99.0); [pi.dev adapter page](https://pi.dev/packages/pi-mcp-adapter?name=mcp)).
- **cc-safety-net** (227.8K/mo) and **@gotgenes/pi-permission-system** (92K/mo) overlap house-guard.
- **@tintinweb/pi-subagents** (181.8K/mo) and **pi-cohort** (6.5K/mo) are alternative subagent packages.

## Unknowns

- Whether jev-eye was unpublished or renamed: npm and pi.dev both return 404, and I did not check further.
- Last-commit dates: GitHub pages rendered without dates for every repo.
- pi-jev-compaction's repo returns 404, so its maintenance state is unknown.
- Download figures differ by source. For pi-jev-compaction: npm API 2,169, pi.dev 2,766, and an older snippet 6,648. For pi-subagents: pi.dev 790.9K, and an older listicle snippet about 443K. Treat all of them as order-of-magnitude.
- I found no public Pi Discord content or official "awesome pi" list. Pi's README names no recommended packages. Community sentiment comes from one vendor listicle (Composio) plus download ranks, which is thin evidence.
- Every Jev savings figure is self-reported by the package author. None has been reproduced independently.
