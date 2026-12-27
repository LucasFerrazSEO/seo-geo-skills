# Monthly SEO and GEO report

Monthly report template with three blocks of numbers: search (Google Search Console and Bing), AI (citation across AI surfaces and traffic from assistants) and conversion. Every metric names its source. Anything not measured shows as n/a.

## How to use

- Compare periods with the same number of days and starting on the same weekday.
- Conversion numbers only drive decisions once measurement is verified and there are 28 days of data after the last change to tags, consent or events.
- AI citation comes from rounds with fixed prompts, with date and raw text saved. A single round is a snapshot, not a trend.
- AI traffic in GA4 is a floor: some visits from assistants arrive without a referrer and land in direct traffic.
- A metric with no data stays n/a. Never estimate to complete the table.

## Header

| Field | What to write | Answer |
|---|---|---|
| **Period and comparison** | Start and end dates of both periods. | |
| **Measurement status** | Draft, partial, ready for validation or cleared. Only "cleared" supports decisions based on conversions. | |
| **Measurement changes in the period** | Tag, consent, event, theme or form, with dates. | |
| **Three-sentence summary** | What changed, the likely cause with the data behind it, the next step. | |

## Search

| Metric | Source | This month | Previous month | Change | Notes |
|---|---|---|---|---|---|
| Organic clicks | Search Console, Performance | | | | |
| Impressions | Search Console, Performance | | | | |
| Average CTR | Search Console, Performance | | | | |
| Average position | Search Console, Performance (read together with impressions) | | | | |
| Queries with the largest gains and losses | Search Console, period comparison | | | | |
| Pages with the largest gains and losses | Search Console, period comparison | | | | |
| Indexed and non-indexed pages | Search Console, Page indexing, with the reason | | | | |
| Rankings for priority searches | Rank tracker, with date and location | | | | |
| Bing clicks | Bing Webmaster Tools, Search performance | | | | |

## Citation across AI surfaces

For each surface: prompts where the brand was cited or recommended over prompts measured, in the same round.

See [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol). See [citation-round-logger](https://github.com/LucasFerrazSEO/citation-round-logger).

| Metric | Source | This month | Previous month | Change | Notes |
|---|---|---|---|---|---|
| Google AI Overviews | Citation round, fixed prompts | | | | |
| Google AI Mode | Citation round, fixed prompts | | | | |
| Gemini | Citation round, fixed prompts | | | | |
| ChatGPT | Citation round, fixed prompts | | | | |
| Perplexity | Citation round, fixed prompts | | | | |
| Claude | Citation round, fixed prompts | | | | |
| Share of voice | Brand citations over citations of all brands in the round | | | | |
| Site pages cited as a source | Links in the round's answers; Search Console generative AI report, when available | | | | |
| Factual errors about the brand | Round answers, with the passage and surface | | | | |

## Traffic from AI

See [ai-referrer-report](https://github.com/LucasFerrazSEO/ai-referrer-report).

| Metric | Source | This month | Previous month | Change | Notes |
|---|---|---|---|---|---|
| Sessions from AI assistants | GA4, classified source or referrer (floor) | | | | |
| Sessions by AI platform | GA4, AI channel group | | | | |
| Landing pages for AI traffic | GA4, landing page filtered by the AI channel | | | | |
| Conversions from AI | GA4, key events filtered by the AI channel | | | | |
| Ambiguous sources | Sources that may be AI, unconfirmed | | | | |

## Conversion

| Metric | Source | This month | Previous month | Change | Notes |
|---|---|---|---|---|---|
| Conversions by type | GA4, key events (form, WhatsApp, call) | | | | |
| Organic conversions | GA4, key events in the organic search channel | | | | |
| Organic conversion rate | GA4, conversions over channel sessions | | | | |
| Pages that generated the most conversions | GA4, landing page with key events | | | | |
| Conversion on mobile and desktop | GA4, device category | | | | |
| Qualified leads | Client's CRM or records | | | | |
| Business Profile interactions | Business Profile, Performance (calls, directions, website clicks) | | | | |
| Usage signals on conversion pages | Heatmap tool: scroll depth, dead clicks, rage clicks | | | | |

## Work and next steps

| Field | What to write | Answer |
|---|---|---|
| **What was done** | Each deliverable with link and date. | |
| **Pages published and updated** | URL, date and what changed. | |
| **Client to-dos** | Access, approvals and information that block the work. | |
| **Next month's plan** | In priority order, each item tied to a number in this report. | |
| **Notes on the data** | What stayed n/a and why, small samples, measurement changes. | |

---

Template from the [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates) repository by [Lucas Ferraz](https://lucasferraz.com), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may adapt it and use it with your clients, keeping the credit.
