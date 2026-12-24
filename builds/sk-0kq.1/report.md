# sk-0kq.1: Can each agent account's remaining quota and reset time be read programmatically?

Probed 2026-12-18 on this Omarchy host. No secret values were read or copied. Three local collectors already do most of this work: `/usr/bin/omarchy-agent-usage-{claude,codex,agy}` (the Omarchy agents panel). Each prints display-ready JSON with `limits[] = {label, percent (used fraction), resetsAt}` when run with `--limits-only`. All three worked live today.

## 1. Claude Code on a claude.ai subscription (Max 20x)

- **Status line JSON** (per session; it only updates while a session runs): `rate_limits.five_hour.used_percentage`/`.resets_at` and `rate_limits.seven_day.used_percentage`/`.resets_at` (epoch seconds). Present only for Pro/Max/Ultra, and only after the session's first API response. A window is dropped once its `resets_at` passes. https://code.claude.com/docs/en/statusline
- **`/usage`** (interactive) shows "your plan's windows and when each resets". There is no documented non-interactive CLI flag for it (`claude --help` has none). https://code.claude.com/docs/en/errors
- **OAuth usage endpoint** (undocumented, used by Omarchy): `GET https://api.anthropic.com/api/oauth/usage` with the CLI's OAuth bearer token from `~/.claude/.credentials.json` and the header `anthropic-beta: oauth-2025-04-20`. It returns buckets `five_hour`, `seven_day`, `seven_day_opus`/`_sonnet`/…, each with a utilization and `resets_at`. It can itself return 429 with `retry-after`. See `/usr/bin/omarchy-agent-usage-claude` lines 68 and 535–590. Live result: `Weekly (7-day) 0.39 used, resets 2026-12-24T07:00Z`, `Fable Weekly 0.45`, tier `Max 20x`.
- **Scope:** per account. Every machine signed into the same claude.ai account reads the same numbers.
- **Limit error text** carries a reset time: "You've hit your session limit / weekly limit" with "`· your session limit resets 3:45pm`". The interactive footer reads "`Usage limit reached · limit resets 3:45pm`". This is local wall-clock time with no date or zone. https://code.claude.com/docs/en/interactive-mode#wait-for-a-usage-limit-to-reset

## 2. Anthropic API key (pi `anthropic/*`)

- **Response headers** on every Messages response: `anthropic-ratelimit-{requests,tokens,input-tokens,output-tokens}-{limit,remaining,reset}` (reset is RFC 3339), plus `retry-after` on most 429s. These are per-minute token-bucket limits, not a quota. https://platform.claude.com/docs/en/api/rate-limits
- **Spend cap:** the monthly tier cap returns 429 `rate_limit_error`, `error_code: enforced_spend_limit_reached`. The message carries the reset ("You will regain access on 2026-09-01 at 00:00 UTC.") but there is **no** `retry-after`. A self-set spend limit returns 400 "You have reached your specified API usage limits…", and that message states when access resumes.
- **Admin API** (`/v1/organizations/usage_report/messages`, `/v1/organizations/cost_report`) gives historical usage and cost only. It never gives a remaining amount. It needs an Admin API key (`sk-ant-admin01-…`), and data lags about 30 minutes. The Rate Limits API reads the configured limits. https://platform.claude.com/docs/en/manage-claude/usage-cost-api
- **Scope:** per organization, shared by every key and machine. Headers are seen only by whoever made the request. pi does not surface them; nothing in the local pi install or config reads them.

## 3. Google AI Ultra: `agy` vs pi `google-ai-ultra/*`

These are **two separate quotas on the same plan**. Google's page says third-party use has "zero impact on your Google Antigravity limits" and the two surfaces "do not share credentials or quota". https://aistudio.google.com/docs/google-ai-plan-in-other-apps

- **agy (Antigravity):** `agy usage --json` (official, read-only, `command.data.groups[].buckets[]` with `window`, `remaining_fraction`, `reset_time` RFC 3339). Groups are "Gemini Models" and "Claude and GPT models", each with a weekly and a 5-hour bucket. Live: Gemini 5-hour 0% remaining, reset `2026-12-18T20:32:36Z`; weekly 32%, reset `2026-12-24T18:45:38Z`; Claude/GPT 100%. Omarchy's collector wraps this. Its fallback is private Cloud Code endpoints (`daily-cloudcode-pa.googleapis.com/v1internal:retrieveUserQuotaSummary`) (`/usr/bin/omarchy-agent-usage-agy` lines 17, 70, 384–400). Scope: per account.
  - Error text carries a relative reset: "`Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 1h54m0s.`" (`~/.local/state/dispatch/limited.json`). `model_fallback.reset_time()` already parses `Resets in 1h54m0s`.
- **pi `google-ai-ultra/*`:** draws on a shared **monthly** "third-party apps" allowance. The allowance runs during a pilot that ends 2027-01-09, and the page gives no reset day. Google says eligible apps "can show your remaining monthly allowance" via `/usage` or `/status`, but documents no API or header for it. I found no quota reader in pi. Scope: per account.
  - Error text has **no reset time**: "`429 You've reached your monthly Google AI Ultra allowance in third-party apps. Switch to a Gemini API key (https://aistudio.google.com/apikey) or wait for it to reset.`"
- I did not verify that both are signed into the same Google identity: that needs credentials (`pi auth check` shows only `oauth`, ready). The quotas are separate either way.

## 4. ChatGPT/Codex subscription (pi `openai-codex/*`)

- **Codex app-server JSON-RPC:** `codex app-server`, then `account/rateLimits/read`. It returns `rateLimitsByLimitId.<id>.{primary,secondary}.{usedPercent, windowDurationMins, resetsAt (epoch)}` and `rateLimitReachedType`, and the server pushes `account/rateLimits/updated`. https://learn.chatgpt.com/docs/app-server (section "account/rateLimits/read")
- **Local files:** each Codex CLI rollout (`~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`) logs `rate_limits: {primary:{used_percent, window_minutes, resets_at}, plan_type, rate_limit_reached_type}`. These records are only as fresh as the last Codex CLI turn. pi does not write these.
- Live via Omarchy (`/usr/bin/omarchy-agent-usage-codex`, app-server RPC, lines 340–410, 584–599): `Weekly (7-day) 1.0 used, resets 2026-12-22T02:02:39Z`, tier `Pro 200`. This matches the limit mark.
- **Scope:** per ChatGPT account. I assume pi's `openai-codex` OAuth and `~/.codex` are the same account (unverified).
- Error text has **no reset time**: "`Codex error: The usage limit has been reached`" (`limited.json`). The reset time has to come from the RPC.

## 5. Gemini API key (AI Studio)

Not configured: `pi auth check --provider google` returns `credentials_not_configured`. Google documents no remaining-quota header or API, only the AI Studio dashboard. RPD limits reset at midnight Pacific. A 429 is `RESOURCE_EXHAUSTED`. https://aistudio.google.com/docs/rate-limits. Scope: per project.

## Summary table

| Account | Remaining | Limit | Reset time | How | Scope | Error carries reset? |
|---|---|---|---|---|---|---|
| Claude Code (Max) | % used, 5h + 7d + per-model weekly | % only | yes, epoch/ISO | `api/oauth/usage` (undocumented); status line `rate_limits`; `/usage` interactive | account | yes, wall-clock "resets 3:45pm" |
| Anthropic API key | per-minute tokens/requests | yes | yes (RFC 3339) | `anthropic-ratelimit-*` headers; Admin API is history only | org | spend cap: yes (date in message); rate 429: `retry-after` |
| agy (Antigravity) | fraction, 5h + weekly per group | % only | yes (RFC 3339) | `agy usage --json` | account | yes, relative "Resets in 1h54m0s" |
| pi google-ai-ultra | not readable | — | unknown (monthly) | none documented | account (separate pool) | **no** |
| ChatGPT/Codex | % used per window | % only | yes (epoch) | `codex app-server` → `account/rateLimits/read`; rollout logs | account | **no** |
| Gemini API key | dashboard only | dashboard | midnight PT (RPD) | none | project | no (`RESOURCE_EXHAUSTED`) |

## What this means for a shared usage table

Every subscription quota is **per account, not per machine**, so one poller per account can fill a table that every host shares. Polling is better than parsing errors. Claude, agy and Codex each expose used% plus an exact reset time (`agy usage --json`, `codex app-server` RPC, and the Claude OAuth usage endpoint, which is undocumented and so may break). The Omarchy collectors already wrap all three. Calling `omarchy-agent-usage-<x> --limits-only` gives one normalized shape with caching and avoids handling tokens ourselves. Two gaps remain: pi's `google-ai-ultra` monthly third-party allowance and the Codex limit error carry no reset time. For Codex the RPC fills the gap. For google-ai-ultra the table can only record "limited since T" with `until: null` (today's `limited.json` behavior). The Anthropic API key has no quota row, only per-minute headroom and a monthly spend cap. Its row should come from the cap's 429 message date, not from polling.
