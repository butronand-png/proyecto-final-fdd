# Verification: domain exclusion in AI answer-engine APIs

All pages fetched on 2026-12-02 from official docs, mostly as raw markdown or discovery JSON, not summaries. Dates and versions are noted where the page shows them. Where a page shows none, treat it as "live as of 2026-12-02". Labels: **TRUE / FALSE / PARTLY / OUTDATED** = verdict on the claim we had. *Inference* = my reading; the docs do not say it outright.

## Summary table

| Engine (API) | Blocklist? | Parameter | Limits | Closed-book? | Pricing (search fee) | Doc | Short quote |
|---|---|---|---|---|---|---|---|
| **Anthropic Claude**, Messages API `web_search` tool | Yes, per request | `blocked_domains` (or `allowed_domains`, not both) | No number stated for Messages API. A long list can fail with `request_too_large`. **64** max is documented only for Managed Agents. No wildcard in host; paths allowed. | Yes (omit tool) | $10 / 1k searches + tokens; failed search not billed | platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool | "Provide `allowed_domains` or `blocked_domains`, not both. If a request includes both, the API returns a 400 error." |
| **OpenAI**, Responses API `web_search` | Yes in the guide, **not in the API reference or SDK types** | `filters.blocked_domains` / `filters.allowed_domains` | Up to 100 each; subdomains included | Yes (omit tool) | $10 / 1k calls + search content tokens at model rates | developers.openai.com/api/docs/guides/tools-web-search (platform.openai.com redirects here) | "you can configure up to 100 `allowed_domains` or up to 100 `blocked_domains`" |
| **Perplexity**, Agent API `web_search` (successor to Sonar) | Yes | `filters.search_domain_filter` with `-domain` entries | Up to 200 entries, each ≤253 chars; domain, subdomain, path or TLD (`.gov`) | Yes, with a caveat (effort presets keep tools on; use `max_tool_calls: 0`) | $2.50 / 1k invocations ($1 / 1k `fast`) + model tokens | docs.perplexity.ai/docs/agent-api/tools/web-search | "Include or exclude up to 200 domains or URLs. Prefix entries with `-` to exclude them." |
| Perplexity, **legacy Sonar** Chat Completions | Yes (legacy) | `search_domain_filter` | **Max 20**, allowlist **or** denylist | (`disable_search`) | n/a (support ended 2026-09-27) | docs.perplexity.ai/docs/legacy/sonar/filters | "maximum of 20 domains or URLs. Use either allowlist OR denylist mode, not both" |
| **Gemini Developer API**, Grounding with Google Search | **No** | none (only `timeRangeFilter`, `searchTypes`) | n/a | Yes | Gemini 3+: 5,000 free queries/month, then $14 / 1k queries; 2.5: per prompt | ai.google.dev/gemini-api/docs/google-search (now aistudio.google.com/docs/google-search) | SDK: `excludeDomains` "This field is not supported in Gemini API." |
| **Gemini on Vertex AI** (now "Gemini Enterprise Agent Platform") | Yes | `googleSearch.excludeDomains` / `exclude_domains` | "default limit is 2000 domains"; exclusion only, no allowlist | Yes | 5,000 free queries/month, then $14 / 1k grounding queries (Gemini 3/4); grounding input tokens free | docs.cloud.google.com/gemini-enterprise-agent-platform/models/grounding/grounding-with-google-search (updated 2026-12-01) | "Optional: List of domains that aren't to be used for grounding." |
| **xAI Grok** (docs.grok.com) `web_search` tool | Yes | `filters.excluded_domains` (or `allowed_domains`, not both) | **Max 5** | Yes | $5 / 1k calls + tokens | docs.grok.com/developers/tools/web-search | "Exclude specific domains from search (max 5)" |
| **You.com** Answer API | Yes | `exclude_domains` (cannot combine with `include_domains`; can combine with `boost_domains`) | Up to 5,000. The limit is on the Search API reference; the Answer API "accepts the same ... domain ... controls". | n/a (always searches) | $5 / 1k calls | you.com/docs/guides/answer/search-controls | "`exclude_domains` and `boost_domains` can be used together" |
| **Exa** `/search` (Deep Search with `outputSchema` returns a synthesized answer) | Yes, on `/search` only; **`/answer` has no domain parameter** | `excludeDomains` | `maxItems: 1200`; paths and `*.example.com` allowed | n/a | `/search` $4–7 / 1k; Deep $12–15 / 1k; `/answer` $5 / 1k | exa.ai/docs/reference/search | "no results will be returned from the matching domains or paths" |
| **Tavily** `/search` + `include_answer` | Yes | `exclude_domains` | Max 150 (include: 300) | n/a | 1 credit basic / 2 advanced; $0.008 per credit pay-as-you-go | docs.tavily.com/documentation/api-reference/endpoint/search | "Maximum 150 domains." |
| **Mistral** Agents/Conversations `web_search` | Org-level only, **not per request** | Admin API `/v1/web-filters` (allowlist or blocklist) | Not stated | Yes | not verified | docs.mistral.ai/llms/studio/agents/agent-tools/websearch/llms.txt | "Filtered results are removed silently." |
| **Brave** Answers (`/res/v1/chat/completions`) | **Not documented** (Goggles exist only on search and LLM-context endpoints) | none | n/a | n/a | $4 / 1k searches + $5 / M tokens | api-dashboard.search.brave.com/documentation/services/answers | (no domain parameter listed; checked via WebFetch summary, lower confidence) |

## Anthropic (Claude web search tool)

**1. `blocked_domains` exists; it cannot be combined with `allowed_domains`: TRUE.**
- The API reference (`/docs/en/api/messages/create`) lists `blocked_domains` on all three versions: `web_search_20250305`, `web_search_20260209` and `web_search_20260318`. `web_search_20260318` is the newest one documented on 2026-12-02. Its description: "these domains will never appear in results. Cannot be used alongside `allowed_domains`." Sending both returns a 400 error.
- Versions `_20260209` and later default to **dynamic filtering**: `allowed_callers` defaults to `["code_execution_20260120"]`, and Claude filters the results in code before reading them. Set `allowed_callers: ["direct"]` to turn it off. That keeps the raw results in the response and the setup simpler.
- Claude Models on Google Cloud (Google managed) and Foundry on Azure offer only `web_search_20250305`.
- If you also give Claude the `web_fetch` tool, it needs its own lists. For web fetch, an entry with a path never matches.

**2. "64-domain cap": PARTLY TRUE.**
- The 64 limit is documented **only for Managed Agents**: "each list holds at most 64 domains" and "Each list holds 1 to 64 domains, each 1 to 255 characters" (managed-agents/tools-web-restrictions).
- The Messages API page and the API reference give no number. They list the tool error `request_too_large`: "The search request is too large, typically because of a long domain filter list."
- Other rules (server-tools#domain-filtering):
  - No scheme.
  - Subdomains are included automatically (`example.com` covers `docs.example.com`). A specific subdomain restricts the entry to that subdomain only.
  - Paths are supported for search (`example.com/blog`).
  - A wildcard is allowed only in the path (`example.com/*`). A host wildcard such as `*.example.com` is rejected with a 400 error.
  - Use ASCII or punycode only.
  - Org-level Console restrictions also apply.
- The Managed Agents page adds:
  - `www.example.com` does not cover `example.com`.
  - Duplicates are rejected.
  - "The search provider matches path suffixes as URL patterns rather than as strict host rules."

**3. "Silently omitted, no error": TRUE for valid entries, with exceptions.**
- Messages API: "Never include results from these domains." Managed Agents: "`web_search` omits results that its domain list does not allow" (web_fetch, by contrast, returns `url_not_allowed`).
- A search where nothing survives returns "an empty `content` list, not an error".
- Exceptions:
  - Malformed entries are rejected at request time with a 400.
  - An over-long list returns a `request_too_large` tool error inside a 200 response.
- **Backfill (how the search backend refills the results) is not documented.** The docs never say whether the backend refills to a constant result count after exclusion.
  - *Inference:* the "search provider matches path suffixes" wording suggests the filter is passed to the provider rather than applied afterwards.
  - Mistral, by contrast, documents "Filtering runs before your result limit applies."
  - Log the number of results per search in each condition.

**4. Pricing: TRUE, with one inconsistency in the docs.**
- "$10 USD per 1,000 searches, plus standard token costs"; "A web search that fails with an error is not billed."
- *Inference:* a search that succeeds with zero results (for example, everything blocked) is billed, because it is not an error.
- The Batch API supports web search, but it throttles web search per organization.
- Discount: the web-search page says "Web search tool calls through the Message Batches API are priced the same as those in regular Messages API requests". The pricing page says the 50% discount is "on both input and output tokens". So **tokens get 50% off and the $10 / 1k search fee does not**.
- Conflict: the batch-processing page says "All usage is charged at 50 percent". Budget the search fee at full price.

**5. API search vs. claude.ai search: not documented.**
- No Anthropic doc compares the two. The Help Center article "Enable and use web search" covers only the consumer toggle.
- Anthropic's docs do not name the search provider. Google's page on Claude web search on Vertex (updated 2026-12-01) lists **"Brave Search"** as the "third-party search service provider selected by Anthropic", for that platform.
- Treat API results as a proxy for claude.ai, not as the same system.

## OpenAI

**6. Domain filtering on the Responses API `web_search` tool: the "allow-list only" claim is OUTDATED, but not settled.**
- The guide documents `filters.allowed_domains` **and** `filters.blocked_domains`, up to 100 each, with subdomains included.
- Its code example sends both lists in the same request, so whether the two can be mixed is unclear.
- The **API reference schema shows only `filters: { allowed_domains }`**. The guide's TypeScript example carries `// @ts-expect-error The published SDK omits this documented API filter.` The changelog has no entry for it.
- **Run a canary test before relying on it.**
- Filters do not work with `web_search_preview` or with the Chat Completions `gpt-5-search-api`.
- Two other useful controls:
  - `tool_choice: "required"` forces a search.
  - `external_web_access: false` gives a cache-only mode, which helps reproducibility.
- Pricing: "$10.00 / 1k calls + Search content tokens billed at model rates". `web_search_preview` on non-reasoning models costs $25 / 1k, with content tokens free.

## Perplexity

**7. `search_domain_filter` with `-domain`: TRUE, but Sonar itself has changed.**
- "Sonar Chat Completions support ended on September 27, 2026." Synchronous calls "are being reformulated as Agent API requests, rolling out gradually by model" (migrate-from-sonar/overview).
- Legacy Sonar rules: max 20, allowlist **or** denylist.
- Current Agent API `web_search` tool: up to 200 entries. The Search API page says "You can mix entries to include with entries to exclude" (for example `["reddit.com", "-reddit.com/r/all"]`). The Agent API page does not repeat the mixing rule.
- `snapshot_as_of` ("Time Machine") can be combined with the domain filter. This is useful for reproducibility.
- Closed-book: leave out `web_search`. Effort presets keep their tools even with `tools: []`; the documented workaround is `max_tool_calls: 0`.

## Google Gemini

**8. Excluding domains: NO on the Developer API, YES on Vertex AI.**
- **Developer API:** the v1beta discovery doc (revision 20261202) `GoogleSearch` has only `timeRangeFilter` and `searchTypes`. js-genai v3.7.0 documents `excludeDomains` as "not supported in Gemini API".
- **Vertex AI**, v1 discovery revision 20261124: `excludeDomains`, "Optional. List of domains to be excluded from the search results. The default limit is 2000 domains."
  - Also `blockingConfidence`, which blocks sites at or above a chosen confidence level.
  - There is no allowlist for Google Search.
  - Limit: 1M grounding prompts per day.
- Developer API paid tier: 1,500 grounding requests per day by default on Gemini 3+.

**9. Terms on storing and analyzing: CONFIRMED, and broader than "links".**
- The restriction covers **Grounded Results**, meaning the model's answer itself, not only the links.
- Gemini API Additional Terms (effective 2026-03-23):
  > "You will not, and will not allow your end user or any third party to, cache, frame, syndicate, resell, analyze, train on, or otherwise learn from Grounded Results or Search Suggestions. … it is a violation of these terms to use Grounding with Google Search to extract or collect one or more of these components for another purpose (for example, using programmatic or automated means to collect Links …)."
- Storage is allowed only up to 2 years "to evaluate and optimize the display of the Grounded Results in your application", or as the end user's chat history.
- Google Cloud Service Specific Terms §20(k) (last modified 2026-11-24) contain the same wording for Vertex.
- **A brand-mention study of grounded Gemini answers appears to violate both, unless Google gives written permission.** Closed-book Gemini is not affected.

## 10. Others (documented only)

- **xAI Grok:** `excluded_domains`, max 5, cannot be combined with `allowed_domains`.
- **You.com Answer API:** `exclude_domains`, up to 5,000 (per the Search API reference).
- **Exa:** `excludeDomains`, 1,200, on `/search` and Deep Search. `/answer` has none.
- **Tavily:** `exclude_domains`, 150, with `include_answer`.
- **Mistral:** org-level allowlist or blocklist through an admin API. Filtering is silent and runs before the result limit. It is not per request.
- **Brave Answers:** no domain exclusion parameter is documented.

## What this means for a cross-engine experiment

- **Engines that support it per request with their own answer model:**
  - Claude (`blocked_domains`; ≤64 is a safe working assumption).
  - Perplexity Agent API (200, mixed lists allowed; pin model and preset).
  - OpenAI Responses (100, but guide-only: verify first).
  - Gemini on Vertex (2,000, legally blocked by the grounding terms).
  - Grok (only 5 domains).
  - **The common denominator is about 64 domains** if Claude is included and Grok is dropped. The Gemini Developer API cannot exclude at all.
- **The engines filter differently, so set up controls:**
  - Match rules differ: subdomains, `www`, paths, TLD entries, wildcards.
  - Whether results are refilled after exclusion is undocumented everywhere except Mistral.
  - The model decides whether to search unless forced. OpenAI documents `tool_choice: "required"`; for Claude, use `max_uses` and prompting.
  - Blocklists change retrieval only, not what the model already knows. Run three arms on every engine: closed-book, search with no block, and search with the block. Also log the cited URLs to check that no blocked domain leaked through.
- **Validity and compliance limits:**
  - No vendor claims its API search matches its consumer app. Results describe the API engines, not ChatGPT, claude.ai, the Perplexity app or AI Overviews.
  - Perplexity's "Sonar" is now served through the Agent API.
  - Docs change quickly, as the OpenAI guide/reference mismatch and the Sonar sunset show. Re-check before running.
  - Get legal sign-off (or drop grounded Gemini) before storing or analyzing Gemini grounded output.
  - Budget the Claude search fee at full price even in batch.
