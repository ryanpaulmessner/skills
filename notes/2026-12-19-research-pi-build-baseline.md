# Pi build baseline: where a build's time goes, launch to accepted report

Ticket: sk-52z.1 (map sk-52z). Date: 2026-12-19. Historical pass only: no builds re-run, no model calls, nothing changed.

## Answer

- Median launch-to-accepted-report over 91 accepted Pi builds (2026-12-16 to 12-19) is **49 min** (IQR 25–82). Fix rounds: 85 builds had 0, 4 had 1 and 2 had 2.
- **Startup and context loading take seconds.** Herdr creating the terminal to the Pi session header takes 0.2–0.3 s (11 live terminals). Session start to the first model request takes 0–1 s. The first model turn takes 2–3 s with 17–29k tokens of starting context. That is under 1% of build time, so trimming extensions, skills or the starting context has little wall-clock to win at startup. Their cost is per turn: every request re-reads that context (sk-52z.2 and .3).
- **Model turns are 6–8% of wall time** (median 5.3 min per build, 4–8 s per turn).
- **Test gates and lock waits dominate the most recent factory cohort** (19 builds on 12-19, mostly Haiku). Gates take 60% of wall time and the shared `gate.lock` takes 23%. Median gate time is 30 min. The worst lock wait was 73 min (docket-iw7). Docket builds wait on one shared lock (`flock …/gate.lock`). Skills builds run 8–10 min unittest suites under `nice -n 19` twice (system Python, then Python 3.9 through uv), with about 8 other builds running at the same time.
- **In the older cohort (72 builds, 12-16 to 12-18), waiting on people dominates.** Waiting for the coordinator or owner inside a session takes 44% of wall time in aggregate, and report-to-review latency another 30%. Medians are small, but the tails run to hours (overnight). The 20 Gemini builds have a median of 79 min end to end but only 22 min of build-side work.
- Harness and model comparisons are **confounded by date, load and gate suite**. Codex builds ran on 12-17 with lighter gates. Haiku builds ran on 12-18 and 12-19 with heavy parallel load and longer gates. Only the controlled re-run below can separate setup effects from load.

## Data sources

| Source | What it gave | Coverage |
|---|---|---|
| `builds/*/loop.md` in skills (192 dirs) and docket (371) | `- Harness:`, `- Model:`, `- Worktree:`, `- Fix rounds:`, `- Reviewed: … at` (accepted-report time), `- Stage log:` JSON | 458 loop records; 109 with a Reviewed stamp; 34 with stage logs (12-19 only) |
| `~/.pi/agent/sessions/*/*.jsonl` (909 files) | header `timestamp` and `cwd`; each assistant message's start (`message.timestamp`), `durationMs`, `usage` (input, output, cacheRead, cacheWrite, cost), `stopReason`; each toolResult's `durationMs` and the bash `command` of its call; `usage` entries with `kind: cache_warm`; `compaction` entries | Matched to builds by session `cwd` == loop `Worktree` |
| `builds/*/gates.json` | gate commands and completion times (`time` is stamped when each gate finishes, `closeout.py` `run_gates`) | gate counts and spans; 24 `gate-fail-*.log` across 17 builds |
| Herdr `hc ls --all --json`, `hc get <addr> --json` (read-only) | `created_ms`, `status_ms`, argv | Only 24 Pi terminals are still listed (11 on this host). Retired terminals are gone, so Herdr served only to validate startup. |
| Coordinator transcript (`~/.claude/projects/-home-rpmessner-dev-utils-skills/<session>.jsonl`) | When `launch.py go/start` ran and what it printed | Explained the prepare→build gaps on 12-19 |
| `~/.pi/agent/auth.json` (types only, no values), `settings.json` | Account type per provider | — |
| sk-0kq.1 report, sk-0kq.3 ticket | Account list, spend order, $100/month API cap, quota readers | — |
| Anthropic pricing page (platform.claude.com/docs/en/about-claude/pricing) | Haiku 5.5 tiered price (≤100k prompt $0.10 in / $0.01 cache hit / $0.50 out; above 100k, 5×), Sonnet 5.5, Opus 5.5 | Pi's recorded costs agree with these rates |

Git history of the build branches was not used. Session logs give per-call timing, so commit times add nothing.

## Method (repeat exactly for the after-run)

For each loop record with harness `pi` (or no Harness line, with Pi sessions in its worktree) and at least one Reviewed stamp:

- **Launch** = the Stage log `start→select` `at`. Without a stage log it is the first Pi session header time; queue time then reads as 0, which is an artifact.
- **Accepted** = the last `- Reviewed:` stamp. The window is launch→accepted. Every interval below is clipped to it.
- **Queue** = launch → first Pi session header. On 12-19 this is `launch.py go` returning `limit reached` (the capacity slot), followed by the coordinator later running `launch.py start`.
- **Pi start** = session header → first model request start. A request starts at `message.timestamp`; its entry `timestamp` is when it ended.
- **Context** = the first turn's `durationMs` and its input + cacheRead + cacheWrite tokens.
- **Model** = the sum of assistant `durationMs`.
- **Gates** = the sum of toolResult `durationMs` for bash calls that match `closeout.py gate|unittest|mix (test|precommit)|cargo (test|nextest|clippy)|gate.sh|scripts/check.py|pytest|house-guard/test.ts|docket check|npm (run )?test|luajit -bl`, plus `sleep N…` calls that poll a backgrounded gate, minus lock wait.
- **Lock** = for each bash call containing `flock <path>`, the time from its start until the last earlier-started call on the same path ended (the holder), clamped to the call's own duration. This is inferred from overlap across all Pi sessions. Waits inside `closeout.py` (`checkout_lock`, `git_lock`) and gate locks held by non-Pi sessions are not visible.
- **Other tools** = the rest of the toolResult durations.
- **Wait on coordinator** = gaps from an assistant turn that ended without `toolUse` to the next user message, gaps between sessions (fix-round relaunch) and `hc wait` calls.
- **Review tail** = last session activity → accepted.
- **Other** = window − all of the above (median 6 s, so the phases account for the time).
- **Active** = queue + Pi start + model + gates (including lock) + tools: the build-side time.

The scripts that produced every number here are in the appendix. Run `python3 baseline.py rows.json && python3 agg.py`.

## Per-phase table (median, IQR in brackets; n = builds)

| Group | n | Fix 0/1/2 | Launch→accepted | Queue | Pi start | First turn | Model | Gates | Lock wait | Other tools | Wait on coordinator | Review tail | Active |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| All Pi | 91 | 85/4/2 | 49.4m (24.5–81.6) | 0s* | 0s (0–1) | 3s (2–3) | 5.3m (3.5–10.9) | 13.5m (6.5–27.4) | 0s (0–0) | 6s (2–25) | 7s (0–7.3m) | 21s (12s–4.1m) | 28.2m (14.0–46.1) |
| Stage-logged cohort 12-19 | 19 | 19/0/0 | 59.1m (38.4–63.2) | 3s (2s–3.7m) | 1s | 2s | 3.6m (2.6–4.6) | 30.2m (14.7–52.7) | 1.9m (0–18.9) | 10s (5s–1.1m) | 0s | 20s (15–45s) | 58.0m (38.1–62.4) |
| Pre-stage cohort 12-16..18 | 72 | 66/4/2 | 44.6m (21.9–91.1) | n/a* | 0s | 3s | 7.0m (3.8–12.5) | 11.9m (5.6–20.3) | 0s | 5s | 16s (0–17.3m) | 22s (11s–10.1m) | 23.7m (10.9–36.6) |
| openai-codex/gpt-6.3-astra | 30 | 28/2/0 | 19.5m (12.4–70.3) | n/a* | 0s | 3s | 7.3m (4.2–10.5) | 7.4m (4.1–13.4) | 0s | 5s | 6s (0–31.2m) | 18s (9s–10.1m) | 14.0m (9.4–25.9) |
| google-ai-ultra/gemini-4-neon | 20 | 20/0/0 | 79.2m (27.2–328.7) | n/a* | 0s | 3s | 7.8m (4.3–14.3) | 7.3m (4.3–11.9) | 0s | 5s | 3.4m (14s–11.4m) | 23.5m (29s–247m) | 22.2m (10.7–26.5) |
| anthropic/claude-haiku-5-5 | 29 | 29/0/0 | 55.6m (36.9–63.2) | 2s (0–3s) | 0s | 2s | 3.6m (2.6–4.6) | 23.7m (16.1–41.3) | 5.3m (0–23.2) | 18s (5s–1.1m) | 0s | 15s (12–29s) | 47.3m (36.6–62.4) |
| anthropic/claude-opus-5-5 | 3 | 3/0/0 | 59.2m (30.0–63.6) | 2s | 1s | 2s | 12.7m (8.3–16.4) | 30.2m (8.0–50.3) | 1.9m (0–12.1) | 28s | 0s | 21s | 58.4m (28.9–63.0) |
| mixed Gemini→Codex (fallback) | 6 | 4/0/2 | 55.8m (49.4–66.3) | n/a* | 0s | 3s | 5.4m | 16.4m | 0s | 2s | 7.9m | 13s | 33.2m |
| Sonnet 5.5, or Haiku+Sonnet | 3 | 1/2/0 | 41–100m | — | — | — | 2.5–12.4m | 35–85m | 0 | — | — | — | — |

\* No stage log, so launch is taken as the session start and queue reads 0.

Share of total wall time, summed over builds: all 91 → model 6%, gates 16%, locks 4%, wait on coordinator 44%, review tail 30%. Stage-logged 19 → queue 4%, model 8%, gates 60%, locks 23%, tools 2%, review tail 2%.

Tokens per build (median): Haiku 4.1M (cache reads 3.95M, cache writes 178k, output 46k, 46 turns); Codex 3.5M (output 12k, 60 turns); Gemini 5.0M (output 45k, 55 turns); Opus 20.3M (106 turns, n=3). Starting context: about 29.4k tokens on Anthropic models and about 16.6k on Codex. Each build had 4–5 `cache_warm` keepalive pings on Anthropic; they cost $5.93 in December. Compaction ran once in 91 builds.

The 12-19 cohort ran with a median of 8 other accepted Pi builds overlapping it (max 12). The earlier cohort had a median of 7 (max 38).

## Unknowns

1. Lock waits are inferred. Waits inside `closeout.py` (checkout/git locks), docket's own locks and gate locks held by non-Pi sessions (Claude Code coordinators, agy) are not separated from gate time.
2. Gate time cannot be split into CPU contention and suite length. `nice -n 19` with about 8 parallel builds stretches suites, and nothing records load.
3. Queue time exists only for the 19 stage-logged builds.
4. Survivorship: only accepted builds are counted. Abandoned and rolled-back builds and the 18 agy builds are excluded. sk-mav's session lived in another worktree (2 turns matched).
5. work_mac builds (13 Pi terminals listed) keep their session logs on that host and are not counted.
6. Wait on coordinator mixes owner answers with coordinator latency. The record does not say which.
7. The "accepted" stamp is the coordinator's Reviewed time, not a separately recorded acceptance.
8. How each account meters cached tokens (Codex window, Ultra allowance) is undocumented, so the quota percentages below are token-proportional guesses.

## Re-run plan

### Brief set (7 briefs, all accepted with 0 or 1 fix round, none waiting on the coordinator in the original)

| Brief | Repo / kind | Original (model, wall, active, turns, tokens) | Why it is in the set |
|---|---|---|---|
| sk-3yv | skills, docs + dispatch task, small | Haiku, 38m, 38m, 18 turns, 1.0M | Smallest build; gate-dominated (33m of Python suites) |
| docket-ivw | docket, Rust bug, small | Haiku, 16m, 16m, 32 turns, 2.1M | Small Rust fix under the shared gate lock (5m wait) |
| sk-em2 | skills, pi extension (TS) + Python, medium | Haiku, 59m, 58m, 47 turns, 3.7M | Exercises house-guard (`node test.ts`) plus both Python gates |
| docket-8pu | docket, Rust bug (journal), medium | Haiku, 30m, 29m, 52 turns, 4.2M | Median docket build |
| sk-i4k.2 | skills, spec/decision doc | Haiku, 63m, 53m, 43 turns, 4.2M | Document-only kind; reading-heavy context |
| docket-web | docket, visual UI bug | Haiku, 91m, 90m, 145 turns, 29.3M | Large, long-context build with UI evidence; tests context growth and compaction |
| sk-xr6.3 | skills, feature with 1 fix round | Haiku+Sonnet, 100m, 98m, 108 turns, 23.7M | Large; the only candidate with a fix round, so fix rounds get exercised |

Together they cover both repos, small, medium and large builds, docs, bug, feature and visual work, and both gate suites (Python unittest and Rust `scripts/gate.sh`). Only 6 accepted builds had fix rounds; sk-xr6.3 is the one with a clean record.

### Method

1. **Prerequisite, unresolved:** `closeout.py gate` writes `builds/<id>/gates.json` (and gate-fail logs) into the ticket repo's main checkout, and briefs tell builds to `hc send` the real coordinator. Re-runs need an isolated records location, for example a re-run ticket id or a scratch `builds/` root, so they don't overwrite the original records or ping t2j6 and t2j7. This needs a small change or a wrapper before any run; it is not decided here.
2. Freeze and record the following, identically for the after-run except the setup under test:
   - the skills SHA (closeout.py and gates come from `~/.agents/skills`), the Pi version and the `settings.json` packages list (hash);
   - the model and thinking level (Pi logs `thinking_level_change`; builds ran `medium`);
   - the machine: this desktop, no other build running (`hc ls` shows no live Pi or agy builds), concurrency 1.
   Concurrency 1 removes lock waits and contention from the setup comparison. Lock waits stay measured by the historical baseline above (fixed elsewhere per sk-52z).
3. For each brief and run: `git worktree add --detach <scratch>/rerun-<id>-<n> <Base SHA from loop.md>`. Copy the brief and rewrite only the coordinator address, the report path and the worktree path. Launch in a Herdr terminal with the same argv `launch.py` uses: `env DEVSERVE_OWNER=<name> pi --model <model> 'Read <brief> and do what it says.'`.
4. Acceptance: the re-run coordinator re-runs the original `gates.json` commands at the re-run head and checks the brief's Done-when criteria, then stamps `Reviewed: <report> at <UTC>` in the scratch loop record. A failed check is sent back as `brief-r2.md` and counts as one fix round. Cap at 2 fix rounds; a third failure counts as not accepted (report it, don't drop it).
5. Answer questions with the original answer if the record has one; otherwise reply "decide and note it". Count that time as wait on coordinator.
6. Runs: **3 per brief → 21 builds per side, 42 total.** Report the median of all 21, each brief's median, the per-phase table above and fix rounds. Serially at about 50 min each, one side takes about 18 h of machine time. Two runs per brief (14 per side) is the cheaper fallback, at the cost of a weaker spread.

### Cost per run of the 7-brief set (one pass), per candidate account

The original passes used 68.3M tokens: 66.3M cache reads, 1.53M cache writes, 0.48M output, under 1k uncached input. Pi recorded $4.46 for them. The other models are scaled by their median tokens per build relative to Haiku: Codex ×0.85, Gemini ×1.21, Opus ×4.9 (Opus rests on n=3).

| Account (Pi provider) | Model | Per pass | 3 runs (one side) | Before + after (42 builds) | State today |
|---|---|---|---|---|---|
| Anthropic API key (`anthropic`, metered) | claude-haiku-5-5 | about $4.5 (68M tok) | about $13 | about $27 | December Pi spend on this host is already over the $100/month cap (sk-0kq.3); credits vs paid unknown (sk-0kq.7) |
| Anthropic API key | claude-sonnet-5-5 | about $15 at Haiku's token profile | about $46 | about $92 | Same cap; the whole month's cap |
| Anthropic API key | claude-opus-5-5 | $30 (same tokens) to about $150 (Opus's observed 5× tokens) | $90–450 | $180–900 | Exceeds the cap |
| ChatGPT Pro, Codex (`openai-codex`, OAuth subscription) | gpt-6.3-astra | about 58M tok (about $40 API-equivalent, not billed) | about 175M | about 350M | The weekly window ran out after about 2.0B tokens (12-15..12-17), so one pass is about 3% of a week and both sides about 18%. Limited now; resets 2026-12-22T02:02Z (sk-0kq.1) |
| Google AI Ultra third-party allowance (`google-ai-ultra`) | gemini-4-neon | about 83M tok | about 250M | about 500M | The allowance ran out on 12-17 after about 244M tokens, so one pass is about a third of a month and 3 runs use all of it. Limited now (144 429s); no reset date; pilot ends 2027-01-09 |

Not candidates: Claude Max (reserved for coordinators and chats, sk-0kq.3) and agy (not a Pi provider). Whichever account pays, both sides of the comparison must use the same model.

## Appendix: scripts (verbatim, as run)

### baseline.py

```python
import json, glob, os, re, sys, statistics as st
from datetime import datetime, timezone
from collections import defaultdict

HOME = os.path.expanduser('~')
REPOS = [f'{HOME}/dev/utils/skills', f'{HOME}/dev/utils/docket']

def ts(s):
    s = s.strip().replace('Z', '+00:00')
    return datetime.fromisoformat(s).timestamp()

# ---- loop records
builds = []
for repo in REPOS:
    for lp in glob.glob(f'{repo}/builds/*/loop.md'):
        d = dict(repo=os.path.basename(repo), id=os.path.basename(os.path.dirname(lp)), dir=os.path.dirname(lp),
                 stages=[], reviewed=[], harness=None, model=None, worktree=None, fix=0, terminals=[], briefs=[])
        for line in open(lp):
            line = line.rstrip('\n')
            if line.startswith('- Harness:'): d['harness'] = line.split(':', 1)[1].strip()
            elif line.startswith('- Model:') : d['model'] = line.split(':', 1)[1].strip().split()[0].rstrip('.')
            elif line.startswith('- Worktree:'): d['worktree'] = os.path.expanduser(line.split(':', 1)[1].strip())
            elif line.startswith('- Fix rounds:'):
                m = re.match(r'\s*(\d+)', line.split(':', 1)[1]); d['fix'] = max(d['fix'], int(m.group(1)) if m else 0)
            elif line.startswith('- Stage log:'):
                try: d['stages'].append(json.loads(line.split(':', 1)[1]))
                except Exception: pass
            elif line.startswith('- Reviewed:'):
                m = re.search(r' at (\S+)$', line)
                if m: d['reviewed'].append(ts(m.group(1)))
            elif line.startswith('- Terminal:'): d['terminals'].append(line.split(':', 1)[1].strip())
        d['briefs'] = sorted(glob.glob(f"{d['dir']}/brief*.md"))
        gj = f"{d['dir']}/gates.json"
        d['gates'] = []
        if os.path.exists(gj):
            try: d['gates'] = [ts(g['time']) for g in json.load(open(gj)).get('gates', [])]
            except Exception: pass
        d['gate_fails'] = len(glob.glob(f"{d['dir']}/gate-fail-*.log"))
        builds.append(d)

# ---- pi sessions
def load_session(f):
    ev = []
    hdr = None
    for l in open(f):
        try: o = json.loads(l)
        except Exception: continue
        if o.get('type') == 'session': hdr = o; continue
        ev.append(o)
    return hdr, ev

sessions = defaultdict(list)  # cwd -> [(start, file)]
for f in glob.glob(f'{HOME}/.pi/agent/sessions/*/*.jsonl'):
    try:
        with open(f) as fh: o = json.loads(fh.readline())
    except Exception: continue
    if o.get('type') == 'session':
        sessions[o.get('cwd')].append((ts(o['timestamp']), f))

GATE_RE = re.compile(r'closeout\.py gate|unittest|mix (test|precommit)|cargo (test|nextest|clippy)|gate\.sh|scripts/check\.py|pytest|house-guard/test\.ts|docket check|npm (run )?test|luajit -bl')
FLOCK_RE = re.compile(r'flock\s+(?:-\S+\s+(?:\d+\s+)?)*(\S+)')

def parse(f):
    hdr, ev = load_session(f)
    calls = {}
    out = dict(file=f, start=ts(hdr['timestamp']), turns=[], tools=[], users=[], models=set(), cachewarm=0, first_ctx=None, errors=0, compactions=0)
    for o in ev:
        if o.get('type') == 'usage' and o.get('kind') == 'cache_warm': out['cachewarm'] += 1
        if o.get('type') == 'compaction': out['compactions'] += 1
        m = o.get('message')
        if not isinstance(m, dict): continue
        end = ts(o['timestamp'])
        r = m.get('role')
        if r == 'user': out['users'].append(end)
        elif r == 'assistant':
            dur = (m.get('durationMs') or 0) / 1000
            u = m.get('usage') or {}
            out['models'].add(f"{m.get('provider')}/{m.get('model')}")
            if m.get('stopReason') == 'error': out['errors'] += 1
            ctx = (u.get('input') or 0) + (u.get('cacheRead') or 0) + (u.get('cacheWrite') or 0)
            if out['first_ctx'] is None and ctx: out['first_ctx'] = ctx; out['first_dur'] = dur
            out['turns'].append(dict(start=end - dur, end=end, dur=dur, inp=u.get('input') or 0, out=u.get('output') or 0,
                                     cr=u.get('cacheRead') or 0, cw=u.get('cacheWrite') or 0, cost=(u.get('cost') or {}).get('total') or 0,
                                     stop=m.get('stopReason')))
            for c in m.get('content') or []:
                if isinstance(c, dict) and c.get('type') == 'toolCall':
                    calls[c['id']] = (c.get('name'), (c.get('arguments') or {}).get('command') or '')
        elif r == 'toolResult':
            dur = (m.get('durationMs') or 0) / 1000
            name, cmd = calls.get(m.get('toolCallId'), (m.get('toolName'), ''))
            kind = 'gate' if name == 'bash' and (GATE_RE.search(cmd or '') or re.match(r'\s*sleep \d+', cmd or '')) else ('hcwait' if name == 'bash' and re.search(r'\bhc wait\b', cmd or '') else 'tool')
            lk = FLOCK_RE.search(cmd or '') if name == 'bash' else None
            out['tools'].append(dict(start=end - dur, end=end, dur=dur, name=name, kind=kind, cmd=cmd, lock=lk.group(1) if lk else None))
    return out

parsed = {}
def sess_for(b):
    return [parse(f) for _, f in sorted(sessions.get(b['worktree'], []))]

# all flock calls across all sessions for lock wait estimation
all_parsed = []
for cwd, lst in sessions.items():
    for _, f in lst:
        try: all_parsed.append(parse(f))
        except Exception: pass
locks = defaultdict(list)
for p in all_parsed:
    for t in p['tools']:
        if t['lock']: locks[t['lock']].append(t)
for lk, lst in locks.items():
    lst.sort(key=lambda t: t['start'])
    for i, t in enumerate(lst):
        held_until = max([o['end'] for o in lst[:i] if o['end'] > t['start']] or [t['start']])
        t['wait'] = max(0.0, min(held_until, t['end']) - t['start'])

by_file = {p['file']: p for p in all_parsed}

rows = []
for b in builds:
    files = [f for _, f in sorted(sessions.get(b['worktree'], []))] if b['worktree'] else []
    if not files: continue
    ps = [by_file[f] for f in files if f in by_file]
    if not ps: continue
    harness = b['harness'] or 'pi(inferred)'
    if b['harness'] and b['harness'] != 'pi': continue
    st_build = [s for s in b['stages'] if s.get('to') == 'build']
    st_select = [s for s in b['stages'] if s.get('to') == 'select']
    launch = ts(st_select[0]['at']) if st_select else ps[0]['start']
    if not b['reviewed']: continue
    # accepted = last Reviewed stamp that is followed by build->review pass, else last
    accepted = max(b['reviewed'])
    if accepted <= launch: continue
    lo, hi = launch, accepted
    def clip(a, z): return max(0.0, min(z, hi) - max(a, lo))
    turns = [t for p in ps for t in p['turns']]
    tools = [t for p in ps for t in p['tools']]
    model_t = sum(clip(t['start'], t['end']) for t in turns)
    gate_t = sum(clip(t['start'], t['end']) for t in tools if t['kind'] == 'gate')
    lock_t = sum(min(t.get('wait', 0), clip(t['start'], t['end'])) for t in tools if t['lock'])
    tool_t = sum(clip(t['start'], t['end']) for t in tools if t['kind'] == 'tool')
    hcw = sum(clip(t['start'], t['end']) for t in tools if t['kind'] == 'hcwait')
    # first request start
    first_req = min((t['start'] for t in turns), default=ps[0]['start'])
    startup = max(0.0, first_req - launch)
    proc = max(0.0, ps[0]['start'] - launch)
    # idle: gaps after a turn ended with stop/error/aborted until next user msg; plus gap from last event to accepted
    idle = 0.0
    for p in ps:
        evs = sorted([(t['end'], 'a', t['stop']) for t in p['turns']] + [(u, 'u', None) for u in p['users']])
        for i, (e, k, s) in enumerate(evs):
            if k == 'a' and s != 'toolUse' and i + 1 < len(evs) and evs[i + 1][1] == 'u':
                idle += clip(e, evs[i + 1][0])
    last = max([t['end'] for t in turns] + [t['end'] for t in tools] + [p['start'] for p in ps])
    tail = max(0.0, hi - min(last, hi))
    # gaps between sessions (fix round relaunch)
    between = 0.0
    for a, z in zip(ps, ps[1:]):
        la = max([t['end'] for t in a['turns']] + [a['start']])
        between += clip(la, z['start'])
    total = hi - lo
    other = total - (startup + model_t + gate_t + tool_t + hcw + idle + tail + between) + clip(lo, first_req) * 0  # startup counted
    first_ctx = ps[0].get('first_ctx'); first_dur = ps[0].get('first_dur')
    tok = dict(inp=sum(t['inp'] for t in turns), out=sum(t['out'] for t in turns), cr=sum(t['cr'] for t in turns), cw=sum(t['cw'] for t in turns), cost=sum(t['cost'] for t in turns))
    models = sorted(set().union(*[p['models'] for p in ps]))
    rows.append(dict(id=b['id'], repo=b['repo'], harness=harness, model=b['model'], session_models=models, fix=b['fix'], total=total,
                     startup=startup, proc=proc, model_t=model_t, gate=gate_t, lock=lock_t, tool=tool_t, hcw=hcw, idle=idle, tail=tail, between=between,
                     other=other, turns=len(turns), first_ctx=first_ctx, first_dur=first_dur, staged=bool(b['stages']), sessions=len(ps),
                     gates=len(b['gates']), gate_span=(b['gates'][-1] - b['gates'][0]) if len(b['gates']) > 1 else None, gate_fails=b['gate_fails'],
                     cachewarm=sum(p['cachewarm'] for p in ps), errors=sum(p['errors'] for p in ps), compactions=sum(p['compactions'] for p in ps),
                     launch=datetime.fromtimestamp(lo, timezone.utc).isoformat()[:16], briefs=[os.path.basename(x) for x in b['briefs']],
                     brief_bytes=os.path.getsize(b['briefs'][0]) if b['briefs'] else 0, **tok))

json.dump(rows, open(sys.argv[1], 'w'), indent=1, default=list)
print(len(rows), 'rows;', len(builds), 'loop records;', sum(1 for b in builds if b['reviewed']), 'with Reviewed')
```

### agg.py

```python
import json,statistics as st
from collections import defaultdict
rows=json.load(open('rows.json'))
for r in rows:
    r['queue']=r['proc']; r['pistart']=r['startup']-r['proc']; r['gate_x']=r['gate']-r['lock']
    r['wait_coord']=r['idle']+r['between']+r['hcw']; r['active']=r['startup']+r['model_t']+r['gate']+r['tool']
    r['tokens']=r['inp']+r['out']+r['cr']+r['cw']
    m=r['session_models']; r['grp']=m[0] if len(m)==1 else 'mixed:'+'+'.join(x.split('/')[1] for x in m)
def q(v):
    v=sorted(v); n=len(v)
    if not n: return '-'
    p=lambda f: v[min(n-1,int(round(f*(n-1))))]
    return v,p(.5),p(.25),p(.75)
def fm(s):
    s=float(s)
    return f'{s/60:.1f}m' if s>=60 else f'{s:.0f}s'
cols=['total','queue','pistart','first_dur','model_t','gate_x','lock','tool','wait_coord','tail','other','active']
groups=defaultdict(list)
for r in rows:
    groups['ALL Pi']+= [r]; groups[r['grp']]+=[r]
    groups['cohort: stage-logged (12-19)' if r['staged'] else 'cohort: pre-stage-log (12-16..18)']+=[r]
print('| group | n | fix rounds (0/1/2) | '+' | '.join(cols)+' |')
for g,rs in groups.items():
    fx=[sum(1 for r in rs if r['fix']==k) for k in (0,1,2)]
    cells=[]
    for c in cols:
        v=[r[c] for r in rs if r.get(c) is not None]
        _,med,lo,hi=q(v); cells.append(f'{fm(med)} ({fm(lo)}–{fm(hi)})')
    print(f'| {g} | {len(rs)} | {fx[0]}/{fx[1]}/{fx[2]} | '+' | '.join(cells)+' |')
print()
print('| group | n | turns | sec/turn | first ctx tok | tokens/build | out tok | cacheRead | cacheWrite | uncached in | pi cost $ | cache_warm pings | errors |')
for g,rs in groups.items():
    def m(f): return q([f(r) for r in rs])[1]
    print(f"| {g} | {len(rs)} | {m(lambda r:r['turns']):.0f} | {m(lambda r:r['model_t']/max(1,r['turns'])):.1f} | {m(lambda r:r['first_ctx'] or 0):.0f} | {m(lambda r:r['tokens'])/1e6:.2f}M | {m(lambda r:r['out'])/1e3:.0f}k | {m(lambda r:r['cr'])/1e6:.2f}M | {m(lambda r:r['cw'])/1e3:.0f}k | {m(lambda r:r['inp'])/1e3:.0f}k | {m(lambda r:r['cost']):.2f} | {m(lambda r:r['cachewarm'])} | {sum(r['errors'] for r in rs)} |")
print()
# share of total
for g in ['ALL Pi','cohort: stage-logged (12-19)']:
    rs=groups[g]; T=sum(r['total'] for r in rs)
    print(g, {c: f"{100*sum(r[c] for r in rs)/T:.0f}%" for c in ['queue','pistart','model_t','gate_x','lock','tool','wait_coord','tail','other']})
print('builds with lock>0:', sum(1 for r in rows if r['lock']>0), 'max lock', max(r['lock'] for r in rows))
print('gate_fail logs', sum(r['gate_fails'] for r in rows), 'builds with gate fail', sum(1 for r in rows if r['gate_fails']))
print('compactions', sum(r['compactions'] for r in rows))
json.dump(rows,open('rows2.json','w'))
```
