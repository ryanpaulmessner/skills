# sk-0kq.7: Can API credit balance and paid spend be read separately?

Researched 2026-12-18 from first-party docs only. No keys were used and no live calls were made. Subscription quotas are covered in `builds/sk-0kq.1/report.md`.

## Anthropic (Claude API, the key `pi` uses)

**Balance: no API.** No documented endpoint or response header returns the credit balance, whether promotional, plan-included or purchased. The balance appears only on the Console Billing page: "Your organization's available credit balance and credit usage are shown on the same Billing page" (https://support.claude.com/en/articles/8977456-how-do-i-pay-for-my-api-usage). Included plan credits are listed under **Promotional credits** with their amount and expiry (https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers). The response headers report only rate limits (`anthropic-ratelimit-*`), not money (https://platform.claude.com/docs/en/api/rate-limits#response-headers).

**Spend: yes, but gross.** `GET /v1/organizations/analytics/cost` (Admin API, beta header `analytics-usage-cost-2026-08-24`) returns USD cost by model, API key, workspace and time bucket. Its `amount` is "the cost after discounts and **before any credits are applied**". Data lags about 4 h and can take up to 24 h. The API requires a Console *organization* with an Admin API key, and "an individual Claude Console account can't create an Admin API key" until it sets up an organization (https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api). The legacy `/v1/organizations/cost_report` is no better (https://platform.claude.com/docs/en/manage-claude/usage-cost-api). **No field splits credits from paid.**

**How money flows.** API usage is prepaid. A card is charged only when credits are bought, by hand or through auto-reload, never per request (support article above). Plan-included credits ($100/month on Max, $200 on Ultra, once claimed by linking a Console org) "are spent first, then any credits you've purchased". They expire at the end of each *plan billing cycle*, with no rollover. Auto-reload looks only at the purchased balance. When every credit is gone, requests fail with "Your credit balance is too low…" (subscriber-credits doc). The docs don't give the order for other promotional grants.

**Spend limits count credits.** "Usage paid with credits counts toward your organization's monthly spend cap." Spend caps reset on the 1st of the calendar month, while credits refresh on the billing cycle (subscriber-credits doc). The same applies to a limit you set yourself (org or workspace): reaching it returns 400 "You have reached your specified API usage limits"; reaching the tier cap returns 429 `enforced_spend_limit_reached` (rate-limits doc). The Spend Limits API (`/v1/organizations/spend_limits`) can read a Console org's limits, but only in early-access preview. Its `period_to_date_spend` report (`/spend_limits/effective`) is "Claude Enterprise organizations only" (https://platform.claude.com/docs/en/api/http/beta/organization/spend_limits).

## Google (Gemini API / AI Studio)

Prepay is the default. Usage comes off the prepay balance in near real time, and at $0 every linked key returns 402. Eligible Google Cloud credits "are consumed before your Prepay credit balance". The $300 Free Trial and Welcome credits **can't** be used for the Gemini API. The balance is shown "directly within the Google AI Studio Billing tab"; no balance API is documented. Monthly tier caps apply per billing account, and the docs don't say whether credits count toward them (https://aistudio.google.com/docs/billing). The Cloud Billing BigQuery export does itemise a `credits[]` array with `type` (`PROMOTION`, `FREE_TIER`, …) on every cost row, so the credit and paid portions *can* be separated after the fact (https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery-tables/standard-usage).

## OpenAI

The Admin API has `GET /organization/costs`, the usage endpoints, and `GET/POST /organization/spend_limit`, a hard monthly limit that returns 429 when reached (https://developers.openai.com/api/docs/guides/admin-apis.md, https://developers.openai.com/api/reference/cli/resources/admin/subresources/organization). There is no official endpoint for the credit balance or for credit grants. Third-party tools use the undocumented `/v1/dashboard/billing/credit_grants`, so treat it as unstable. Whether costs are reported before or after credits isn't documented.

## Summary

| Provider | Credit balance via API | MTD spend via API | Credits vs paid split | Credits first? | Provider spend limit counts credits? |
|---|---|---|---|---|---|
| Anthropic | No (Console Billing page only) | Yes, Admin cost endpoint, gross, 4–24 h lag, needs an org Admin key | No | Plan credits first, then purchased; other promos undocumented | **Yes** (documented) |
| Google Gemini | No (AI Studio Billing tab) | Via Cloud Billing BigQuery export | Yes, `credits[].type` per row | Eligible Cloud credits before prepay | Undocumented |
| OpenAI | No official endpoint | Yes, `/organization/costs` | Undocumented | Undocumented | Undocumented |

## What this means for tracking credits separately from paid spend

On Anthropic, the provider's own spend limit can't serve as "$100 of paid spend, credits excluded". Credit usage counts toward it, so a $100 org limit would cap credits plus paid spend together. The feature has to enforce the paid-only cap itself. The workable model is a local ledger. Record the known credit grant and when it expires (for Max, $100 per plan billing cycle, read by hand from the Billing page). Sum the gross cost, either from the Admin `analytics/cost` endpoint or, with less lag, from each response's `usage` tokens × price. Because plan credits are drawn first, paid spend = max(0, cumulative cost since the credit refresh − grant). Two caveats follow. First, the credit cycle isn't the calendar month, so a credit cycle can straddle two calendar months of the owner's $100 cap. Second, any provider-side spend limit has to be set at cap + grant, or left as a backstop only. Reading the cost endpoint also needs an Admin key on a Console organization, which is a separate secret from `pi`'s inference key. Google is the only provider here that labels credit versus paid on each cost row.
