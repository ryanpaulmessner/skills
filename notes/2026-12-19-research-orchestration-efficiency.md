# Orchestration-layer efficiency: what works outside the agent harness

Date: 2026-12-19. Read-only research: nothing installed, changed or run. Sources are public pages, plus the two local notes this builds on: `notes/2026-12-19-research-pi-build-baseline.md` (the baseline, sk-52z.1) and `notes/2026-12-19-research-build-wait-split.md` (sk-myi). Scope: Herdr, docket, the new foreman runner (spec sk-xr6.7) and the handoffs to its builder and reviewer agents. Pi harness internals and test-gate speed (sk-f6d, docket-ngi) are out of scope.

## How to read this against our baseline

- Median launch to accepted report is 49 min. Model turns are 6–8% of that, startup under 1%.
- In the newest builds, gates are 60% and the shared gate lock is 23%. Both are handled by other tickets.
- In the stage-logged cohort (wait-split note), owner approval is **16.5%** of wall time and coordinator-side time is **7.5%**. In the older cohort, waits on people were 44%.
- Fix rounds are rare: 85 of 91 builds had none.
- A Haiku build costs well under a dollar on the API. Prompt caching already works inside builds: 3.95M of 4.1M tokens per build are cache reads. December API spend is over its monthly cap. Opus builds use about 5× the tokens.

What follows from that:
- Anything that only trims model tokens can move wall time by at most a few percent. Its value is money and rate limits.
- Any technique that adds parallel builds adds gate-lock contention, which is already 23%.
- The wall-time levers left at our layer are **waiting on people** and **mechanical coordinator steps**.

## 1. Summary, ranked by expected value for us

| # | Option | Layer | Main effect for us | Evidence strength | Verdict |
|---|---|---|---|---|---|
| 1 | Deterministic runner owns mechanical stages; event-driven waits | runner, Herdr | Wall time: removes coordinator latency (7.5% now, tails of hours before) and coordinator tokens | Strong (Agentless; Anthropic guidance; our own logs) | **Adopt** (already decided) |
| 2 | Cut owner-approval latency: push notice when a PR is ready, one approval queue | Herdr, docket | Wall time: targets 16.5% (tail to 52 min) | Our data only; no published study | **Adopt** |
| 3 | Fixed model and effort per stage, set in worker files | runner | Money and rate limits: cheap models for writing and triage jobs, strong ones only where judgment needs it | Moderate (Aider, Factory, Anthropic) | **Adopt** |
| 4 | Structured handoff packets for reviewer, question and writing agents | reviewer handoff, docket | Quality and tokens: small, complete inputs instead of transcripts | Moderate (Anthropic, Chroma); counterpoint from Cognition | **Adopt** |
| 5 | Quota-aware account choice at launch | runner | Rate limits and money: avoid hitting the API cap or Codex weekly window mid-build | Our data; provider headers documented | **Adopt** |
| 6 | Template-first writing jobs (PR body, close evidence) | runner | Money, small speed gain; one fewer agent per build | Moderate (Agentless-style "less agent") | **Trial** |
| 7 | Overlap stages: prepare the next build and the PR draft while waiting | runner | Wall time on queue and publish steps (single-digit %) | Weak for our case (general speculative-execution work) | **Trial** |
| 8 | Keep a stable shared prompt prefix across sessions | runner (launch argv, brief placement) | Pennies per build on Haiku; about $0.14 per session on Opus; under 1 s TTFT | Strong for caching in general; small for us | **Adopt** as free hygiene |
| 9 | Resume the builder session for a sent-back round | runner | Tokens on 6 of 91 builds | Weak; cache TTL usually lapses during gates | **Trial**, low priority |
| 10 | TypeSafe/Jev called from the runner (routing, triage, question screening) | runner | Unclear; sub-second calls, $0.042/M input | Vendor docs only; no orchestration results | **Skip** |
| 11 | Learned or dynamic routers (RouteLLM, OpenRouter Auto, FrugalGPT cascades) | runner | Money in theory | Strong on chat and QA; none on agentic coding | **Skip** |
| 12 | Batch APIs and flex tiers | runner | 50% off single-shot calls | Strong (vendor docs) but fits few of our jobs | **Skip** for now |
| 13 | Best-of-N or parallel builds per ticket | runner | Quality on hard tickets; more gate load | Strong on SWE-bench coverage; cost scales with N | **Skip** (maybe design rounds later) |
| 14 | Prompt compression (LLMLingua) on handoffs | reviewer handoff | Tokens on already small documents | Mixed; more hallucinations | **Skip** |
| 15 | Multi-agent fan-out inside a stage | runner | Faster research-type tasks; about 15× tokens | Strong for research, weak for coding | **Skip** |
| 16 | Plan or workflow caching across builds | runner, docket | Tokens on repeated task types | One paper, not on coding | **Skip** (revisit) |
| 17 | GitHub merge queue for base-moved republishes | runner | Removes about 2 republishes a day | Vendor docs; clashes with head-pinned Approve | **Skip** for now |

## 2. Options

### 1. Deterministic runner for mechanical stages, with event-driven waits

**What it is.** Code, not an LLM, takes routine transitions: select, prepare, launch, publish, wait for Approve, integrate and close-out. The runner waits on Herdr events and docket records instead of an agent polling. This is the phase-2 runner itself.

**Layer.** Runner, using Herdr events (spec non-negotiable: "Herdr events not screen scraping").

**Evidence.**
- Agentless replaces an agent loop with a fixed localize, repair and validate pipeline. It scored 32.00% on SWE-bench Lite at $0.70 per issue, the best and cheapest among open-source agents at the time: https://arxiv.org/abs/2407.01489 (v1 reported 27.33% at $0.34).
- Anthropic's guidance: "Agentic systems often trade latency and cost for better task performance." It recommends the simplest solution, adding complexity only when needed: https://www.anthropic.com/engineering/building-effective-agents
- Our data (wait-split note): coordinator-side time is 7.5%, with a review-to-publish tail of 16–39 min in 4 builds. In the older cohort, waits on people and coordinators were 44% of wall time, with overnight tails.

**Expected effect.**
- Speed: removes coordinator reaction tails. Medians are already small (0.4 min report to review), so the gain is in the tails.
- Tokens and money: a standing Claude Code coordinator stops spending turns on polling and bookkeeping.
- Quality risk: low for steps the stage log shows are routine. Owner Q1 and Q2 keep judgment with agents.

**Cost to adopt.** The runner build itself (already planned).

**Verdict: Adopt.** It is already decided. The evidence backs keeping every non-judgment step deterministic.

### 2. Cut owner-approval latency

**What it is.**
- When a PR reaches merge-approval, the runner (through Herdr) raises a desktop or terminal notice.
- docket keeps one ordered "waiting for you" list, so approvals arrive promptly rather than in one batch.
- No change to the approval rule (Approve stays on the current head).

**Layer.** Herdr for the notice; docket for the list, which already shows PRs on its Pull requests screen.

**Evidence.**
- Ours only. Owner approval is 16.5% of wall time across 23 builds: median 3.8 min, IQR 1.3–22.8, max 52.1.
- Most of that time came from one batch: 8 approvals between 05:58 and 06:15 on 12-19 waited 223 min in total.
- I found no published study of approval-notification latency for agent pipelines.

**Expected effect.** This is the largest wall-time share left at our layer after gates. Even halving the tail is worth more than every token-side option combined. No quality risk.

**Cost to adopt.** Small: a notification hook on the merge-approval stage.

**Verdict: Adopt.** Measure approval latency before and after from the stage log.

### 3. Fixed model and effort per stage

**What it is.** Each worker file names a model and an effort level that suit its job. Examples: a strong model for design and review, a cheap one (Haiku) for PR bodies, close-out evidence and question triage. This is static per-stage routing, not per-request routing.

**Layer.** Runner (factory worker files; factory decisions 10 and 17 already put the model there).

**Evidence.**
- Aider's architect/editor split: o1-preview planning with DeepSeek or o1-mini editing reached 85% on Aider's editing benchmark, a then state of the art: https://aider.chat/2024/09/26/architect.html
- R1 as architect with Sonnet as editor reached 64.0% on Aider's polyglot benchmark at 14× less cost than the previous o1 result: https://aider.chat/2025/01/24/r1-sonnet.html. These are Aider's own benchmarks, by the tool's author.
- Factory documents a separate spec-mode model from the coding model, for example a Haiku or Sonnet default with an Opus spec model: https://docs.factory.ai/cli/configuration/mixed-models (vendor guidance, no numbers).
- Claude Code subagents take a per-agent `model` field, for example Haiku for exploration: https://code.claude.com/docs/en/subagents
- Anthropic suggests routing "easy/common questions to smaller, cost-efficient models like Claude Haiku": https://www.anthropic.com/engineering/building-effective-agents
- The effort parameter trades thoroughness for tokens on one model: https://platform.claude.com/docs/en/build-with-claude/effort. The page gives no percentages.

**Expected effect.**
- Speed: none worth noting, since model time is 6–8%.
- Money: real. Opus builds use about 5× the tokens of Haiku builds at a higher price, and the API is at its cap. Keeping Opus to the few jobs that need it, and putting writing and triage agents on Haiku or subscription harnesses, protects the cap.
- Quality risk: medium if the cheap tier gets judgment work, so keep the reviewer on a strong model.

**Cost to adopt.** Low: fields in worker files, which phase 1 already reads.

**Verdict: Adopt.** Static per stage, chosen from fix-round and reviewer-disagreement data, not a router.

### 4. Structured handoff packets

**What it is.** Each agent the runner starts gets a fixed-shape input, never the previous agent's transcript.
- **Reviewer:** ticket, brief, diff, `gates.json` result and the build's report.
- **Question agent (Q9):** question, brief, ticket and spec links.
- **Writing agents:** report fields and diff stat.

Agents return fixed-shape output, such as the verdict record (pass, findings, sent back) from Q2.

**Layer.** Reviewer handoff. docket holds the packet as a build record, so a restart rebuilds it (Q7 default: no database).

**Evidence.**
- Anthropic's multi-agent system has subagents "store their work in external systems, then pass lightweight references back" to avoid a game of telephone: https://www.anthropic.com/engineering/multi-agent-research-system
- Anthropic's context-engineering post says subagents return "a condensed, distilled summary... (often 1,000-2,000 tokens)" and treats context as "a finite resource with diminishing marginal returns": https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Chroma's context-rot report (18 models): reliability drops as input grows, even on simple tasks. Focused prompts of about 300 tokens beat full histories of about 113k tokens: https://research.trychroma.com/context-rot
- Anthropic's long-running harness keeps progress files and a feature list between sessions so a fresh session can orient itself: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Counterpoint: Cognition argues that decisions made from partial context conflict, and that agents should share full traces: https://cognition.ai/blog/dont-build-multi-agents. Their 2026 follow-up says multi-agent works when "writes stay single-threaded": https://cognition.ai/blog/multi-agents-working (I read this only through secondary summaries). A reviewer that reads and judges, and never writes, fits that pattern.

**Expected effect.**
- Quality: positive, because every reviewer sees the same inputs.
- Tokens: a packet is a few thousand tokens; a builder transcript is millions.
- Speed: marginal.

**Cost to adopt.** Low to medium: define the packet and verdict shapes, which the spec leaves to the writer.

**Verdict: Adopt.** Include the full diff and gate output verbatim; summarize only the prose.

### 5. Quota-aware account choice at launch

**What it is.** Before a launch, the runner reads remaining headroom per account and picks the worker's harness and model, or holds the launch. It uses the Anthropic API spend against its monthly cap, the Codex weekly window and Gemini quotas. This turns the factory's `x-house` fallback list (Neon, then Carbon, then Pi) into a decision made up front, instead of a relaunch after a mid-build failure.

**Layer.** Runner. Out-of-quota marks stay per host as live state (factory decision 17).

**Evidence.**
- Ours: the Codex weekly window ran out after about 2.0B tokens over 12-15..12-17 (baseline note, sk-0kq.1). API spend for December is over the cap. Relaunching 14 builds by hand was a cited cost in the factory spec.
- Anthropic returns per-request rate-limit headers and documents its limits: https://platform.claude.com/docs/en/api/rate-limits

**Expected effect.**
- Fewer mid-build failures and relaunches.
- Protects the cap.
- Wall-time effect depends on how often quotas bite, which is unknown.

**Cost to adopt.** Medium: readers for each account (sk-0kq.3 has some).

**Verdict: Adopt.**

### 6. Template-first writing jobs

**What it is.** Owner Q10 accepted agents for three writing jobs: the brief fill, the PR body and title, and the close evidence. Where the build's report already has structured fields, the runner fills a template in code. It calls an agent only for the parts a template cannot write, such as the "For you" prose. The house `pr` skill rule still governs the body's shape.

**Layer.** Runner.

**Evidence.** The same "less agent" line as Agentless and Anthropic's workflow guidance (option 1). There is no direct study of PR-body generation.

**Expected effect.** Saves one agent start per job per build: seconds to a minute, and a little money. It also removes a source of variation. The quality risk is a flat or wrong body if the report's fields are incomplete.

**Cost to adopt.** Low to medium. It needs the report format to carry the fields.

**Verdict: Trial** on one job (close evidence is the most mechanical). Compare the output with agent-written bodies.

### 7. Overlap stages and prepare speculatively

**What it is.** The runner starts work it will probably need before the stage that needs it:
- the PR draft while review runs
- the next ticket's brief while the current build gates

It throws the work away if the earlier stage fails. Nothing may push after Approve: a push voids it (factory decision 3).

**Layer.** Runner.

**Evidence.** Speculative Actions (ICLR 2026) predicts an agent's next action with a fast model and commits on a match. It reports next-action accuracy of up to 55%, with large latency cuts in gaming, e-commerce and web-search environments: https://arxiv.org/abs/2510.04371. That is not coding or orchestration. Our own queue time is 4% and publish 1.2% of wall time.

**Expected effect.** Small: a few percent at most. Wasted work is cheap because these jobs are small.

**Cost to adopt.** Medium: state-machine branches for cancelling.

**Verdict: Trial** later, after the runner's stage log shows where the waits are.

### 8. Stable shared prompt prefix

**What it is.** Keep the system prompt, tools and loaded skills byte-identical across sessions. Put everything build-specific (ticket id, worktree path, date, brief) after the stable part, in the first user message. Cache hits then also span sessions.

**Layer.** Runner (how it composes the launch and brief). The harness decides the rest.

**Evidence.**
- Anthropic caches the prefix in the order tools, system, messages. A change at one level invalidates that level and everything after it.
- Reads cost 0.1× base input (0.05× on Opus 5.5 and Sonnet 5.5). Writes cost 1.25× for a 5-minute TTL and 2× for 1 hour.
- Caches are isolated per organization and workspace.
- Source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- An independent study over 500+ agent sessions found 41–80% lower API cost and 13–31% better time to first token across three providers. Placing dynamic content at the end did better than naive full-context caching, which sometimes raised latency: https://arxiv.org/abs/2601.06007
- Gemini applies implicit caching by default on 2.5 and later models: https://developers.googleblog.com/en/gemini-2-5-models-now-support-implicit-caching/

**Expected effect.**
- Inside a build we already get about 96% cache reads, so the remaining gain is the first write of the ~29k-token prefix per session.
- Money: about $0.003 per Haiku session, and about $0.14 per Opus 5.5 session (29k × ($5 − $0.20)/M). Worth doing for reviewer agents, which run once per judgment.
- Speed: under 1 s.

**Cost to adopt.** Near zero if done when the runner's launch is written.

**Verdict: Adopt** as hygiene. Do not build anything for it.

Note on the cache keepalive pings Pi sends: they cost a few dollars in December. A 30-minute gate outlives the 5-minute TTL, so the pings are the cheaper way to keep the cache. Leave them.

### 9. Resume the builder session on a sent-back round

**What it is.** When review sends a build back, the runner resumes the builder's session instead of starting a fresh one. Claude's Agent SDK supports resume and fork by session id: https://code.claude.com/docs/en/agent-sdk/sessions. Pi has its own session files.

**Layer.** Runner.

**Evidence.**
- For: continuity is Cognition's argument above.
- Against: context-rot findings (option 4).
- The cache benefit holds only within the TTL (5 min or 1 h), and a review round plus gates usually exceeds 5 min.
- No study compares resume with fresh for fix rounds.

**Expected effect.** Small: 6 of 91 builds had fix rounds. It would save a re-orientation of a few turns.

**Cost to adopt.** Low.

**Verdict: Trial** only if fix rounds become common. The owner chose a fresh reviewer per call (Q2); keep that.

### 10. TypeSafe/Jev used from the runner

**What it is.** Call Jev's API directly from the runner for typed judgments: `choice` (which model tier for this ticket), `score` (risk of a diff) or `noul` (is this build question already answered by the brief?). Jev returns probabilities, not text: https://docs.typesafe.ai/

**Layer.** Runner.

**Evidence.**
- Vendor docs only: "fast, structured judgments that your code branches on". TypeSafe also says Jev "is not a drop-in replacement" for a coding agent's model: https://docs.typesafe.ai/introduction/coding-agents.md
- Price: $0.042 per million input tokens, output free: https://typesafe.ai/pricing
- I found no published accuracy figures for code review, ticket triage or routing.
- Our sk-52z.5 report estimates about 0.7 s per call. It notes that every call sends text (code, logs, the brief) to a third party, which is the owner's call.

**Expected effect.**
- Money: negligible either way.
- Speed: none; the decisions it would make take seconds with a Haiku call or a rule.
- Quality: unknown, with no calibration data for our questions.

**Cost to adopt.** Low code cost, but it adds a data-flow decision and a vendor dependency.

**Verdict: Skip.** Revisit only if the runner gets a high-volume classification step where a Haiku call is measurably too slow or costly. Then run Jev against Haiku on recorded cases first.

### 11. Learned or dynamic routers and cascades

**What it is.** A router model chooses a strong or weak model per request:
- RouteLLM: https://arxiv.org/abs/2406.18665
- OpenRouter Auto, formerly powered by Not Diamond, now its own engine that weighs price, cache and benchmarks: https://openrouter.ai/docs/guides/routing/routers/auto-router
- FrugalGPT cascades, which escalate when a scorer rejects an answer: https://arxiv.org/abs/2305.05176

**Layer.** Runner.

**Evidence.**
- RouteLLM: costs cut "by over 2 times in certain cases" without loss on MT-Bench and MMLU-type tasks.
- FrugalGPT: up to 98% cost reduction matching GPT-4 on its datasets (73% and 59% on the others).
- Factory's Router claims frontier performance at lower cost per session than Opus (vendor claim, no numbers): https://factory.ai/product/router
- All of the measured results are on single-turn chat and QA. None is on multi-hour agentic coding with test gates.

**Expected effect.** For us, per-request routing would sit inside the harness. Per-ticket routing at launch is option 3 with a classifier in front, and we have no labelled data to train or check one. Cascades on builds would mean re-running a failed cheap build on a strong model. That doubles gate time, which is the expensive part.

**Cost to adopt.** Medium, plus an account and a data flow (OpenRouter).

**Verdict: Skip.** Use static per-stage tiers (option 3). Escalation after repeated stuck review rounds already exists in `x-house`.

### 12. Batch APIs and flex tiers

**What it is.** Asynchronous requests at a discount.
- **Anthropic Message Batches:** 50% off. Most batches finish within 1 hour, with a 24-hour maximum. It stacks with caching, with cache hits "best-effort", 30–98% typical: https://platform.claude.com/docs/en/build-with-claude/batch-processing
- **OpenAI Flex:** synchronous but slower, priced at Batch rates: https://developers.openai.com/api/docs/guides/flex-processing

**Layer.** Runner, for jobs nobody waits on.

**Evidence.** The prices are vendor documentation, so they are reliable as prices.

**Expected effect.**
- Batch is one request per item. An agentic job needs many turns, and each turn could wait up to 24 hours, so builds, reviews and question agents cannot use it.
- What fits is single-shot text such as a README draft at epic close or a lesson-ticket draft. Those cost cents.
- Codex and Claude subscription harnesses do not use these APIs at all.

**Cost to adopt.** Medium: a separate async path.

**Verdict: Skip** for now. Reconsider if the runner gets a nightly single-shot job with real volume, such as a sweep summarizing many records.

### 13. Best-of-N or parallel builds per ticket

**What it is.** Launch N builders on the same ticket and pick one by tests or a reviewer. Examples:
- Codex cloud's attempts (1–4, each in its own container), documented mainly by third parties: https://codex.danielvaughan.com/2026/04/01/codex-cloud-exec-best-of-n-attempts/ and https://openai.com/index/introducing-codex/
- CodeMonkeys.

**Layer.** Runner.

**Evidence.**
- CodeMonkeys reached 57.4% on SWE-bench Verified for about $2,300 in total. Parallel sampling raised coverage to 69.8%, and choosing the right candidate was the hard part: https://arxiv.org/abs/2501.14723
- Anthropic notes that coding has "fewer truly parallelizable tasks than research": https://www.anthropic.com/engineering/multi-agent-research-system

**Expected effect.**
- Quality gain would be small: 85 of 91 builds needed no fix round.
- Cost is N× tokens and N× gate runs, landing on a lock that is already 23% of wall time.

**Cost to adopt.** Medium: selection logic and worktree fan-out.

**Verdict: Skip** for builds. A possible later trial: design rounds for visible changes, where the owner picks between 2 drafts and no gates run.

### 14. Prompt compression on handoffs (LLMLingua and similar)

**What it is.** A small model deletes low-information tokens before a prompt is sent.

**Layer.** Reviewer handoff.

**Evidence.**
- LLMLingua-2: 2–5× compression and 1.6–2.9× end-to-end speedup on its benchmarks: https://arxiv.org/abs/2403.12968
- An independent empirical study found that all compression methods increased hallucinations: https://arxiv.org/abs/2505.00019
- A 2026 re-run could not reproduce LLMLingua-2's published results in its setup: https://arxiv.org/abs/2606.24083

**Expected effect.** Our handoff packets are already small (option 4), and code diffs must not be cut token by token. Savings would be negligible, with a real quality risk.

**Verdict: Skip.** Shorten handoffs by structure, not by compression.

### 15. Multi-agent fan-out inside a stage

**What it is.** A lead agent spawns parallel subagents, for example several researchers.

**Evidence.**
- Anthropic's multi-agent research system beat single-agent Opus by 90.2% on its internal research eval.
- It uses about 15× the tokens of chat (agents alone use about 4×).
- Parallel tool calls cut research time by up to 90%.
- Token use explains 80% of the performance variance.
- Anthropic says coding parallelizes less well than research.
- Source: https://www.anthropic.com/engineering/multi-agent-research-system

**Expected effect.** Builds: more tokens, no gate relief. Research tickets like this one could use it, but that choice belongs inside the agent.

**Verdict: Skip** at the orchestration layer.

### 16. Plan or workflow caching across builds

**What it is.** Store a plan template from a finished run and adapt it for similar tasks.

**Evidence.** Agentic Plan Caching reports 50.31% lower cost and 27.28% lower latency at 96.61% of best accuracy across five workloads (v2, NeurIPS 2025). None of those workloads is multi-file coding: https://arxiv.org/abs/2506.14852

**Expected effect for us.** Our briefs differ per ticket. The house skills and the brief template already act as a plan cache.

**Verdict: Skip.** Revisit if the stage log shows many near-identical tickets, such as dependency bumps.

### 17. Merge queue for base-moved republishes

**What it is.** GitHub's merge queue tests each PR against the latest base before it merges: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue

**Evidence.** Vendor documentation. On our side, there were 2 base-moved republishes on 12-19 (wait-split note).

**Expected effect.** Small. It also changes how a merge happens, and the merge-approval guard checks owner approval at the pinned head. That interaction is untested.

**Verdict: Skip** for now.

### Published practices of other orchestrators, in brief

- **Claude Code subagents:** each runs in its own context window with its own tools and a `model` field, and returns only its result: https://code.claude.com/docs/en/subagents. This supports options 3 and 4.
- **OpenAI Codex cloud:** one container per task and parallel attempts (option 13). Repo instructions live in AGENTS.md: https://openai.com/index/introducing-codex/
- **Devin (Cognition):** single-threaded writes and shared context; skeptical of multi-agent writing. This supports a read-only reviewer.
- **OpenHands:** its summarizing condenser claims up to 2× lower cost per turn at equal performance (vendor, a small SWE-bench subset): https://openhands.dev/blog/openhands-context-condensensation-for-more-efficient-ai-agents. Independent work found that simple observation masking halves cost and matches summarization: https://arxiv.org/abs/2508.21433. Both are harness internals; they are pointers for sk-52z, not this layer.
- **SWE-agent:** interface design such as a 100-line file viewer and guarded edits drives solve rate: https://arxiv.org/abs/2405.15793. Also harness-side.
- **Factory:** separate spec and coding models (option 3), plus a session router (vendor claim).
- **Amp:** replaced compaction with "handoff" (a new thread from a drafted prompt and file list) in October 2025: https://ampcode.com/news/handoff. Its rebuilt CLI went back to automatic compaction at 90%: https://ampcode.com/news/neo. So for long-running sessions the vendors don't agree. Our builds are short and seldom compact (1 in 91), so this does not decide anything for us.
- **Aider:** the architect/editor split (option 3).

## 3. Unknowns

1. **Approval latency causes.** The wait-split note shows owner time but not why: away, batching on purpose, or not noticing. That decides whether a notice (option 2) helps.
2. **Reviewer cost.** No reviewer agent exists yet, so tokens per review and which account pays are unknown. Whether a reviewer can run on the Claude subscription through headless Claude Code, rather than the metered API, needs a check of Anthropic's terms for automated use. I did not verify it.
3. **Where the December API spend went** (builds, Opus builds or other tools). This sets how much options 3 and 5 are worth. The sk-0kq tickets may answer it.
4. **Account metering.** How the Codex and Gemini subscriptions count cached tokens is undocumented (baseline unknown 8), so quota-aware launch (option 5) works from estimates.
5. **Merge queue and the approval guard.** Whether GitHub's merge queue keeps the head-pinned Approve valid is untested.
6. **Jev accuracy** on our kinds of questions: there is no published data.
7. **Evidence quality.** Most cost claims come from vendors or from benchmarks run by the tool's own authors (Aider, OpenHands, Factory, Amp). The independent results cited are Agentless, CodeMonkeys, the "Complexity Trap" paper, the prompt-caching evaluation, Chroma's context-rot report and the prompt-compression studies. None of them measures an orchestration layer like ours, where gates and people dominate wall time.
8. **Secondary-only sources.** Codex best-of-N details and Cognition's 2026 follow-up were read only through secondary summaries.
