# Content brief per page

One brief per page, new or updated. It gathers what the page needs to be found in search, cited by AI and generate inquiries, before anyone writes the first line.

## How to use

- Fill it in with checked data: volume with source and date, SERP read on the day, facts with a primary source.
- On a page that already gets traffic or citations, the passage that ranks stays as it is. The brief says what is added, it does not rewrite what works.
- A field with no data stays blank or n/a.
- Keep the brief with the published page, for the next update.

## Page

| Field | What to write | Answer |
|---|---|---|
| **URL or proposed slug** | Short, with the main keyword, no date. | |
| **Page type** | Service, article, glossary entry, category, local page, tool. | |
| **New or update** | If it is an update: what already ranks or is cited, and stays. | |
| **Owners and deadline** | Who writes, who reviews, who approves, date. | |

## Search

| Field | What to write | Answer |
|---|---|---|
| **Main keyword** | With monthly volume, source and lookup date. | |
| **Related keywords** | Only those the same page can serve. See [serp-overlap](https://github.com/LucasFerrazSEO/serp-overlap). | |
| **Search intent** | Informational, commercial, transactional or local, with a sentence on what the person wants to solve. | |
| **Dominant page type in the top 10** | List, guide, service page, tool, video. Read on the SERP of the day. See [serp-dominant-type](https://github.com/LucasFerrazSEO/serp-dominant-type). | |
| **SERP features** | AI Overview, People also ask, local pack, videos, images. | |
| **Other pages on the site for the same term** | If there are any, decide which one owns the term before writing. See [gsc-cannibalization-finder](https://github.com/LucasFerrazSEO/gsc-cannibalization-finder). | |

## AI and citation

| Field | What to write | Answer |
|---|---|---|
| **Questions the page should answer in an AI assistant** | The way a customer asks them, in natural language. | |
| **Likely sub-questions** | What AI tends to search for to build the answer: price, timing, comparison, requirements, risks. | |
| **Who is cited today** | Sources and brands AI cites for these questions, with date and surface. | |
| **What no cited source answers** | Own data, experience, example or criterion that only this page will have. | |

## Reader

| Field | What to write | Answer |
|---|---|---|
| **Who reads it and when** | Profile and decision stage: understanding the problem, comparing, ready to hire. | |
| **Direct answer** | The answer in two sentences, which opens the page and stands on its own. See [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint). | |
| **Objections to address** | Taken from the SEO brief or from sales. | |

## Structure

| Field | What to write | Answer |
|---|---|---|
| **H1** | With the main keyword. On an update, keep the wording that already ranks. | |
| **SEO title** | Measured in pixels, not characters, so it is not truncated. See [snippet-pixel-measure](https://github.com/LucasFerrazSEO/snippet-pixel-measure). | |
| **Meta description** | What the reader finds on the page and the next step. | |
| **Proposed H2s and H3s** | Each H2 answers a sub-question. No skipped heading levels. See [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint). | |
| **Formats** | Table, list, step by step, FAQ, calculator. What the SERP and AI show for the term. | |
| **Entities and terms that must appear** | Names, concepts, standards, places and brands tied to the topic. | |
| **Facts and sources** | Every number with a primary source and year. Without a source, cautious wording or the number goes. | |
| **Images and video** | Original where possible, with descriptive alt text. | |

## Links

| Field | What to write | Answer |
|---|---|---|
| **Incoming links** | Pages on the site that will link to this one, with the anchor for each. See [internal-link-audit](https://github.com/LucasFerrazSEO/internal-link-audit). | |
| **Outgoing internal links** | One link per destination URL, with a descriptive anchor. | |
| **External sources** | Official documentation, standards, studies, with access date. | |

## Conversion

| Field | What to write | Answer |
|---|---|---|
| **Main action** | What the reader should do after reading, and the button text. | |
| **Proof near the action** | Review, approved case study, professional license, written guarantee. | |
| **Form and conversion event** | Which form, and which GA4 key event records the submission. | |
| **Mobile check** | Visible button, working form, nothing covering the content. | |

## Publishing

| Field | What to write | Answer |
|---|---|---|
| **Schema** | JSON-LD types. Visible FAQ identical to the FAQPage, question by question. See [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check). | |
| **Banned claims** | Promises of rankings or results, numbers without a source, terms banned in the industry. | |
| **Review before publishing** | Facts, links, title, meta, schema, mobile, spelling. | |
| **When to measure again** | Rankings and citation 2 to 4 weeks after publishing, with the same tool and the same prompts. | |

---

Template from the [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates) repository by [Lucas Ferraz](https://lucasferraz.com), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may adapt it and use it with your clients, keeping the credit.
