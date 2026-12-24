# sk-52z.5: Is a paid TypeSafe key worth it for Pi builds?

Research note for map sk-52z. Written 2026-12-19. Read-only: nothing was installed, no key was requested or used, and only public pages were fetched.

## Answer

**Conditional, and it leans no.** The money is not the issue: Jev costs about $0.002 to $0.01 per build. What decides it is that:

1. **The key barely changes compaction.** Pi compacted in 7 of 707 sessions over the last 14 days (sessions with at least 20 messages), so pi-jev-compaction almost never runs in a build.
2. **For pi-jev-lens, the real choice has three options, not two.** Today's mock classifier is already compressing build output and causes recalls: 405 compressed results and 238 `recall` calls across 115 logged sessions. The options are the mock (today), lens off, or real Jev. Turning lens off costs nothing and needs no key.
3. **Real Jev sends code and logs off the machine.** Every large tool result sends a preview of up to 1,500 characters to TypeSafe, along with the brief and the agent's reasoning. That is a privacy decision only the owner can make.
4. **The likely gain is below the noise of a 22 to 98 minute build.** Real Jev adds roughly 0.7 s per large result, with a median of 12 per session (about 8 to 20 s per build). It may save a few recall turns of about 6 s each.

Recommendation: before anything else, measure **lens off** against **today's mock** on the sk-52z.1 baseline; it needs no key and no data leaves the machine. Add a real-Jev arm only if the owner accepts the data flow below. Adopt Jev only if it beats lens off on median launch-to-accepted-report without adding fix rounds. Drop the compaction package from builds whatever the outcome; that call belongs to sk-52z.2.

## What TypeSafe is

- TypeSafe AI, Inc., 255 California St, Suite 1300, San Francisco. It calls itself "an AI lab building machine-native intelligence infrastructure for automation." Its site names no people. [typesafe.ai], [privacy policy]
- **Jev** is a "System One" model. You send it a `state` (text, JSON or images) plus typed questions (`choice`, `score`, `noul`, `box`), and it returns probabilities instead of generated text. [docs.typesafe.ai] Its docs say it "is not a drop-in replacement" for a coding agent's model. [coding-agents]
- Models: `jev-latest` points to `jev-1.14.0` and `jev-preview` to `jev-1.16.0`. Both packages use `jev-latest`. [models]

## What the key changes

### What the key switches on

`TYPESAFE_API_KEY` is read by every installed jev package, not just the two this ticket names:

| package | without a key | with a key in the environment |
|---|---|---|
| pi-jev-compaction 1.0.0 | Pi's built-in LLM summary | On Pi's `session_before_compact` only: keep/drop/truncate decisions from Jev, encoded into a verbatim summary |
| pi-jev-lens 0.5.2 | deterministic **mock** classifier, which still compresses | Real Jev picks the view for each tool result of at least 1,200 tokens |
| pi-jev 0.7.0 | routing fails closed | Jev routing calls; one request per prompt when `PI_JEV_AUTO=1` |
| @bismawy/pi-jev-eye 0.2.1 | regex gate only | Can gate diffs through Jev |
| @each1024/pi-jev-route 1.0.6 | local fallback | Jev model selection at subagent dispatch |

A real-Jev test arm therefore has to fix which packages are loaded, or the result mixes the effects of all of them (see sk-52z.2).

### Current state on this machine

- The owner already has a key. the owner's local shell file defines an interactive `pi()` wrapper that reads the key from the owner's password manager and sets `PI_JEV_AUTO=1 JEV_LENS_LOG=0`. The key's value was not read.
- **Builds never get the key.** `skills/dispatch/scripts/launch.py:1336-1339` starts builds as `hc run … -- env DEVSERVE_OWNER=… pi --model …`. `env` runs the `pi` binary directly and skips the zsh function.
- The lens logs agree. Of the 115 `session_start` lines across 99 build worktrees' `.pi/jev-lens.log`, 114 show `"mock":true`. The one `false` session logged nothing after it started.
- So the question is less "buy a key" than "pass the existing key into builds". Pay as you go is the only self-serve plan. This note did not check whether the owner's account has billing or credits.

### pi-jev-compaction: calls and data

Source: `~/.pi/agent/npm/node_modules/pi-jev-compaction/src/jev/{client,request,state,compact}.ts`.

- **Trigger:** only when Pi decides to compact (`manual`, `threshold` or `overflow`), not on every turn.
- **Calls:** it batches questions so each request stays under 30k estimated tokens, with state capped at 25k. Batches go out concurrently (`Promise.all`). It makes `POST https://api.typesafe.ai/v1/systemone` with a raw `fetch` call: no timeout, only Pi's abort signal.
- **Data sent:** the whole conversation, oldest first:
  - user and assistant text (long texts shortened to their first 400 and last 150 characters)
  - each tool call's input as JSON, up to 1,000 characters (commands, paths, edit contents)
  - a note of each tool result's size, but not its content
  - the goal, taken from the last three user prompts at 500 characters each

  Builds have little to gain: they rarely compact, and Pi still keeps the recent region word for word.

### pi-jev-lens: calls and data

Source: `jev-lens/dist/presend.js`, `lens.js`, `@typesafe-ai/sdk/dist/index.mjs`.

- **Trigger:** every text tool result of at least 1,200 estimated tokens, before it is sent to the model. This sits on the critical path.
- **Calls:** a `choose` request, followed by an `expand` request when an outline or `sections` view wins. Each has a 15 s timeout. The SDK retries twice on 408, 429, 5xx or connection errors, with backoff of up to 5 s. Worst case is therefore about 45 s or more per result, and Pi waits for it.
- **Data sent per call:**
  - `task.first_user_request` (the build brief, 600 characters)
  - `latest_user_message` (400 characters)
  - `agent.text_before_call` (600 characters)
  - the tool name and its arguments (300 characters)
  - **for each candidate view, a preview of the actual output**: 1,500 characters for `full`, 900 for each other view
  - for `expand`, 240 characters from each code block

  Source code, test logs and anything secret printed to the terminal can leave the machine. Unlike pi-jev-route, which has a `sensitive` regex check, neither package filters secrets.
- **Volume in our builds** (mock logs, sessions with more than 5 model calls, 115 sessions): per session, a median of 13 large results (p90 27) and 12 with candidate views (p90 24). Real Jev would get one call for each of those, plus `expand` calls.

## Price

From [pricing] and [models], fetched 2026-12-19:

- Pay as you go (self-serve): **$0.042 per million input tokens; output is free.** The state is billed once per request, plus the tokens of each question. Data is not used for training without consent.
- Promotion: 50% off `jev-1.16.0` only (that is, `jev-preview`) until 2026-12-31 UTC. Both packages default to `jev-latest` (1.14), so they don't get the discount.
- A US-only endpoint costs 1.1× the rate. A custom plan (through sales) adds zero data retention, higher rate limits, a BAA and SSO.
- Rate limits are set per organization in tokens per second and requests per second, and are shown in the console. No figures are published.
- No free tier or credits are listed.

**Estimated cost per build** (my arithmetic):

- **Lens:** 12 to 24 calls at roughly 2k to 5k tokens each is 25k to 120k tokens, or **$0.001 to $0.005**.
- **Compaction,** when it runs: 1 to 3 requests at up to 30k tokens each is **$0.001 to $0.004**.
- **pi-jev with auto routing on:** about one request per prompt, a few cents a month at most.

Even 100 builds a month comes to well under $1. The money is not what decides this.

## Latency and expected effect

- **TypeSafe's claim:** Jev took 0.114 s against 8.566 s for an LLM on their own System One example. [typesafe.ai] This is a vendor figure on a short request.
- **jev-lens author's measurements** [STATUS.md]:
  - about 700 ms per presend call; post-send classification 400 to 800 ms
  - live Pi presend runs: 3/3 passed on every variant, and cost fell from 72.9k to 56.1k cost units per run (−23%)
  - "12 of 19 large results compressed, one recall"
  - the README reports "8 % lower cost, 17 % smaller final prompt, the same pass rate, zero recalls"

  These are cost and token figures, not wall-clock speed. The only wall-clock table is for post-send pruning, which is off by default; there, Jev made runs *slower*: 709 s → 763 to 780 s, with pass rate 13/13 → 11 to 12/13.
- **Our mock today:** 405 results compressed and 238 recalls. That is about 0.6 recalls per compressed result, against roughly 0.05 reported for real Jev. The median is 2 recalls per session. The median gap between model calls is 6.2 s (p90 20.5 s), so the mock may cost about 12 to 40 s of extra turns per build. Lens savings are small: a median of about 5k tokens per session, counted once.
- **Expected net effect of real Jev on build speed:**
  - about 8 to 20 s more spent waiting on Jev
  - maybe 10 to 40 s fewer recall turns
  - against builds of 22 to 98 minutes

  That is ±1% at best, below what a small run set can detect. A quality effect (fewer fix rounds) is possible but unmeasured for this kind of work.
- **Compaction:** no expected effect on build speed, because builds almost never compact.

## Data sent off the machine; privacy

- **Lens:** up to 1,500 characters of output from every large file read, test run or grep, plus the brief excerpt and the agent's reasoning. Paths show the home directory and username.
- **Compaction:** the whole conversation text plus tool inputs.
- **TypeSafe's terms** [privacy policy]:
  - Individual-use inputs fall under the privacy policy; business use falls under the customer agreement.
  - No fixed retention period ("as long as reasonably necessary").
  - It "may disclose personal data … to vendors that provide artificial intelligence services".
  - No training without consent.
  - Zero data retention only by request, on a custom plan.
- **House rule:** agents never put private details in requests to outside services unless the user explicitly asks. Turning the key on for builds sends repo content and paths to TypeSafe on every large result. The owner needs to approve that explicitly, per repo. Repos with secrets nearby, such as dotfiles, are the riskiest. Nothing in either package redacts.

## Measurement plan (against the sk-52z.1 baseline)

Use the same fixed re-run briefs, model and account as sk-52z.1. Change only the lens setting:

| arm | setting | key | data off the machine |
|---|---|---|---|
| A (baseline) | as today: lens with the mock | none | none |
| B | `JEV_LENS_PRESEND=0` | none | none |
| C (only with owner approval) | real Jev lens; the key is passed into the build's `env` by the launcher for this run only; the other jev packages are unloaded or kept the same as in A | existing key | yes, as above |

- **Order:** run B first. Run C only if the owner approves the data flow and B does not already settle the lens question. For example, if B is as fast as A with no more fix rounds, lens is a removal candidate and Jev never needs testing.
- **Metrics:** for each run, record:
  - median launch-to-accepted-report and fix rounds (as in sk-52z.1)
  - from `.pi/jev-lens.log`, kept on (`JEV_LENS_LOG=1`, the default for builds): number of `recall` events, `presend` count, `ms` per presend (real Jev latency), and model input tokens from `usage` events
  - TypeSafe spend from the console after the arm
- **Size:** match sk-52z.1's briefs × repetitions, so each arm costs the same as the baseline. Given the expected effect of ±1%, more than 3 repetitions per brief will not resolve speed. Treat fix rounds and recalls as the deciding signals, and wall time as a check that nothing got slower.
- **Cost of each arm:**
  - **Model quota:** one full build per brief per repetition, the same as the baseline run. With an assumed 5 briefs × 3 repetitions, that is 15 builds of 22 to 98 minutes each. This is the real cost, and it lands on whichever account sk-52z.1 names.
  - **TypeSafe money:** $0 for A and B; under $0.10 for all of C (15 builds × at most $0.005). It can be read in the console afterwards.
- **Optional cheap check before C:** `jev-lens/eval/presend-replay.ts` replays recorded Pi sessions offline. It still sends session content to TypeSafe, so it needs the same approval as C. It costs no model quota and well under $0.01, and it compares Jev's decisions with the mock's, but not build time.

## Unknowns

- Whether the owner's existing key is on a billed account, has credits, and what its rate limits are. These are only shown in the console, which this note did not visit.
- Real Jev latency from this network on our state sizes: the logs only contain mock `ms` values (0 to 9 ms).
- Whether real Jev keeps code at "full" more often than the mock for our briefs. That would cut recalls, but also savings.
- Retention period for API inputs on pay as you go, and which AI vendors TypeSafe shares data with.
- Whether `jev-latest` will move to 1.16. The changelog was not checked.
- Recall counts are events, not distinct results; a result recalled twice counts twice.

## Sources

**Local package sources** (`~/.pi/agent/npm/node_modules/`):
- `pi-jev-compaction/{README.md,NOTICE,src/jev/*.ts,src/extension.ts}`
- `pi-jev-lens/README.md`, `jev-lens/dist/{presend,lens,config}.js`
- `@typesafe-ai/sdk/dist/index.mjs`: base URL, 10 s default timeout, 2 retries
- `pi-jev/{README.md,src/jev.ts}`, `@bismawy/pi-jev-eye/{README.md,extensions/core.ts,extensions/layer1.ts}`, `@each1024/pi-jev-route/lib/router.ts`

**Local data:**
- `~/dev/**/.pi/jev-lens.log` (99 logs, 115 session starts)
- `~/.pi/agent/sessions/*/*.jsonl` (707 sessions in the last 14 days)
- the owner's local shell file (the `pi()` wrapper; key value not read)
- `skills/dispatch/scripts/launch.py:1336-1339`

**Public pages, fetched 2026-12-19:**
- [typesafe.ai]: https://typesafe.ai
- [pricing]: https://typesafe.ai/pricing
- [privacy policy]: https://typesafe.ai/legal/privacy-policy
- [docs.typesafe.ai]: https://docs.typesafe.ai/
- [models]: https://docs.typesafe.ai/models.md
- [coding-agents]: https://docs.typesafe.ai/introduction/coding-agents.md
- [STATUS.md]: https://raw.githubusercontent.com/dizk/jev-lens/main/STATUS.md
- https://github.com/tamaratran/fast-jev-compaction (no measured results published)
