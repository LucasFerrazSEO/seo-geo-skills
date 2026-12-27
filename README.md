# SEO and GEO skills for Claude Code

**English** | [Português](README.pt-BR.md) | [Español](README.es.md)

Sixteen SEO and Generative Engine Optimization (GEO) skills for Claude Code and other agents that read `SKILL.md`. The agent works from evidence: eleven skills run scripts that measure, so the finding comes from code you can read, run and put in CI, and five answer from checked datasets, guides and checklists with the source of each rule.

By [Lucas Ferraz](https://lucasferraz.com), SEO and GEO specialist in Brazil since 2007. Code under MIT, data under CC BY 4.0. To cite, see [Cite this repository](#cite-this-repository).

## Install

In Claude Code:

```
/plugin marketplace add LucasFerrazSEO/seo-geo-skills
/plugin install seo-geo-skills@seo-geo-skills
```

In any other agent, copy the folder of the skill you want from `skills/` to the agent's skills directory. Each folder is self-contained.

Python 3.9 or later. Most scripts use only the standard library. The ones that fetch pages need:

```
pip install -r requirements.txt
```

## Skills

| Skill | Ask it | What runs |
|---|---|---|
| [`geo-lint`](skills/geo-lint/SKILL.md) | "Can AI search cite this page?" | 5 offline checks: paragraph length and vague openings, self-contained section openings, heading structure, visible FAQ versus `FAQPage`, `nosnippet` directives |
| [`ai-readiness`](skills/ai-readiness/SKILL.md) | "Can GPTBot and ClaudeBot read my site?" | 0 to 100 technical score, robots.txt against a sourced list of AI bots, llms.txt validator, page as text |
| [`schema-graph`](skills/schema-graph/SKILL.md) | "Is my JSON-LD connected?" | `@graph` integrity (`@id`, references, isolated nodes), `sameAs` audit with Wikidata, 12 JSON-LD templates for Brazilian businesses and 35 international ones |
| [`cannibalization`](skills/cannibalization/SKILL.md) | "Do these two pages compete?" | Search Console export split by URL, overlap of the top 10 between searches, dominant page type of a result page |
| [`site-structure`](skills/site-structure/SKILL.md) | "Which pages are orphans or duplicates?" | internal link crawl, sitemap `lastmod` audit, near-duplicate pages and sections without template text |
| [`ai-visibility-measure`](skills/ai-visibility-measure/SKILL.md) | "Do ChatGPT and Gemini recommend my brand?" | open measurement protocol, 374 prompts for 25 niches in three languages, round logger and summary |
| [`ai-traffic`](skills/ai-traffic/SKILL.md) | "Do AI bots visit my site, and how many visits come from ChatGPT?" | AI crawler hits in the server log, sessions and conversions from AI assistants in a GA4 export, regex for a GA4 channel group |
| [`snippet-check`](skills/snippet-check/SKILL.md) | "Will Google cut my title?" | estimated pixel width of title and description on desktop and mobile, `og:image` existence and real size |
| [`local-seo`](skills/local-seo/SKILL.md) | "Where should I list my business?" | 326 directories in 14 countries, 26 Google Business Profile fields with limits and rules, review policies of 11 platforms |
| [`international-seo`](skills/international-seo/SKILL.md) | "Is my hreflang right?" | guide with official sources, 16 cases with their type of evidence, URL structure of 14 large sites, correct examples |
| [`backlink-types`](skills/backlink-types/SKILL.md) | "Is this link safe?" | 29 types of link and mention with who speaks, required `rel`, SEO and GEO effect and risk |
| [`website-checklists`](skills/website-checklists/SKILL.md) | "What do I check before launch?" | 20 checklists from domain to online store, plus brief, onboarding and monthly report templates in three languages |
| [`topical-map`](skills/topical-map/SKILL.md) | "Which pages should this site have?" | open map format with JSON Schema and a validator CLI (`validate`, `render`, `coverage`, `diff`) |
| [`quality-rater`](skills/quality-rater/SKILL.md) | "Rate this page like a quality rater" | page facts extracted by code, closed rubric, rating rules from Google's Search Quality Rater Guidelines, HTML report for one page or a whole site |
| [`pt-br-prose-lint`](skills/pt-br-prose-lint/SKILL.md) | "Este texto está com cara de genérico?" | six structural patterns in Brazilian Portuguese, keyword density and top n-grams |
| [`brazil-compliance`](skills/brazil-compliance/SKILL.md) | "Can a doctor in Brazil publish before and after photos?" | advertising rules of 11 professional councils and 14 regulated sectors, 39 legal requirements for a business website, each with the official norm |

## How it works

Each skill is a folder with a `SKILL.md` and the scripts it calls or the data it reads.

1. You ask in plain language. The agent picks the skill by its description.
2. The agent runs the script on your file, URL or export, or looks up the rule in the dataset.
3. The agent reports what was found in your language, with the evidence or the source, and proposes the change.

The agent is told not to add findings of its own under a script's name, not to invent a number and not to promise a result. Every threshold is a default you can change by flag, and none is presented as a number used by a search engine.

You can also run any script directly:

```
python skills/geo-lint/scripts/citability_lint.py page.html --strict
python skills/cannibalization/scripts/gsc_cannibalization_finder.py skills/cannibalization/examples/gsc-export-example.csv
cd skills/topical-map && python -m topicalmap validate templates/topical-map.json
```

## What this does not do

- It does not promise positions on Google or citations by AI systems. The checks remove known obstacles and describe what was measured.
- It does not write your content. The skills review, measure and plan.
- It does not call a paid API. One optional flag (`serp_overlap.py --fetch`) uses a search API key if you have one.
- `brazil-compliance` is a content check with the official source for each rule. It is not legal advice.

## Language

`SKILL.md` files are in English. Script messages, `--help`, exported files and the quality rater report are in English; the agent reports to you in your language. The Portuguese option names of the source repositories also work, as aliases. The heuristics of `pt-br-prose-lint` and the filler lists of `geo-lint` are specific to Portuguese. The data of `ai-visibility-measure`, `brazil-compliance`, `local-seo`, `international-seo` and `backlink-types` is in English, Portuguese and Spanish. The checklists of `website-checklists` are in Brazilian Portuguese and its templates in the three languages.

## Where the scripts and data come from

The scripts and datasets come from 39 open repositories by the same author, each with full documentation: [github.com/LucasFerrazSEO](https://github.com/LucasFerrazSEO). In this plugin the scripts have their output in English; checks and thresholds are the same as in the source repositories. The exception is `quality-rater`, published here first. This plugin changes by release. See [CHANGELOG.md](CHANGELOG.md).

## Tests

```
python tests/validate.py
```

Checks every `SKILL.md` (frontmatter, name, description length), every script path a skill mentions and runs the offline examples.

## Contributing

Open an issue with the input that produced a wrong or missing finding. A false positive with a reproducible file is the most useful report.

## Cite this repository

Ferraz, L. (2026). *SEO and GEO skills for Claude Code* (version 1.0.0). https://github.com/LucasFerrazSEO/seo-geo-skills

Citation metadata in [CITATION.cff](CITATION.cff).

## License

Code and JSON-LD templates: [MIT](LICENSE). Data and text (`*.json` under `data/`, `ai_bots.json`, the measurement protocol, the topical map specification, the international guide, the checklists and the working documents): [CC BY 4.0](LICENSE-DATA).
