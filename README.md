**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# SEO and GEO skills for Claude Code

[![Code: MIT](https://img.shields.io/badge/Code-MIT-yellow.svg)](LICENSE) [![Data: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg) [![validate](https://github.com/LucasFerrazSEO/seo-geo-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/LucasFerrazSEO/seo-geo-skills/actions/workflows/validate.yml)

**SEO and GEO skills** are instructions and tools that teach an AI agent to do one search optimization task well. This Claude Code plugin has sixteen of them, for SEO and Generative Engine Optimization (GEO), and they also work in other agents that read `SKILL.md`.

An AI agent asked to audit a site can give an opinion that sounds like a measurement. Here the finding comes from evidence. Eleven skills run scripts that you can read, run and put in CI, and five answer from checked datasets, guides and checklists with the source of each rule.

Created and maintained by Lucas Ferraz, SEO and Generative Engine Optimization specialist in Brazil, with code under the MIT license and data under CC BY 4.0. To cite it, use **Cite this repository** on GitHub (`CITATION.cff`).

```mermaid
flowchart LR
  A["<b>Plan</b><br/><br/>topical-map<br/>local-seo<br/>international-seo<br/>backlink-types"]:::item
  B["<b>Write and review</b><br/><br/>geo-lint<br/>quality-rater<br/>snippet-check<br/>pt-br-prose-lint<br/>brazil-compliance"]:::item
  C["<b>Fix the site</b><br/><br/>ai-readiness<br/>schema-graph<br/>site-structure<br/>cannibalization<br/>website-checklists"]:::item
  D["<b>Measure</b><br/><br/>ai-visibility-measure<br/>ai-traffic"]:::item
  A --> B --> C --> D
  classDef item fill:#dbe7f5,stroke:#1f3a5f,color:#10233b
```

The skills are independent. Use one alone or follow the order of a project.

## Contents

- [At a glance](#at-a-glance)
- [Install](#install)
- [Skills](#skills)
- [First questions to try](#first-questions-to-try)
- [How it works](#how-it-works)
- [Language](#language)
- [Where the scripts and data come from](#where-the-scripts-and-data-come-from)
- [Questions](#questions)
- [Limitations](#limitations)
- [Related repositories](#related-repositories)
- [Tests](#tests)
- [Contributing](#contributing)
- [Cite this repository](#cite-this-repository)
- [Author](#author)
- [License](#license)

## At a glance

| | |
|---|---|
| What it is | Claude Code plugin with 16 SEO and GEO skills, their scripts and their data |
| Who it is for | SEO and GEO practitioners, developers, content teams and agencies that work with an AI agent |
| Problem it solves | Audits written by AI with invented findings, numbers without a source and results that nobody can repeat |
| What it includes | Command line checks, 374 prompts to measure AI visibility, 326 business directories, 47 JSON-LD templates, 20 checklists and the Brazilian advertising rules for regulated professions |
| Requirements | Claude Code or another agent that reads `SKILL.md`. Python 3.9 or later for the scripts |
| Cost | Free, with no sign-up. No paid API is required |
| Languages | Skills and script output in English. Data in up to three languages, see [Language](#language) |
| Limitations | It does not run JavaScript, does not write content and does not predict rankings |
| License | Code MIT, data CC BY 4.0 |
| Author | Lucas Ferraz |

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

## First questions to try

After the install, ask in plain language and say which page, file or site to check:

- **Before publishing:** "Check whether AI search can cite draft.html";
- **AI crawlers:** "Can GPTBot and ClaudeBot read example.com?";
- **Search Console:** "Find queries split between two URLs in this export";
- **Quality:** "Rate example.com/services like a quality rater".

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

## Language

`SKILL.md` files are in English. Script messages, `--help`, exported files and the quality rater report are in English; the agent reports to you in your language. The Portuguese option names of the source repositories also work, as aliases. The heuristics of `pt-br-prose-lint` and the filler lists of `geo-lint` are specific to Portuguese. The data of `ai-visibility-measure`, `brazil-compliance`, `local-seo`, `international-seo` and `backlink-types` is in English, Portuguese and Spanish. The checklists of `website-checklists` are in Brazilian Portuguese and its templates in the three languages.

## Where the scripts and data come from

The scripts and datasets come from 39 open repositories by the same author, each with full documentation: [github.com/LucasFerrazSEO](https://github.com/LucasFerrazSEO). In this plugin the scripts have their output in English; checks and thresholds are the same as in the source repositories. The exception is `quality-rater`, published here first. This plugin changes by release. See [CHANGELOG.md](CHANGELOG.md).

## Questions

### What is a Claude Code skill?

A Claude Code skill is a folder with a `SKILL.md` file that tells the agent when to act and which steps to follow. It can include scripts and data. The agent reads the description of each skill and loads the one that matches your request.

### How do I check if ChatGPT and Claude can read my website?

The `ai-readiness` skill checks robots.txt against a sourced list of AI bots, validates llms.txt and shows the page as text. It gives a technical score from 0 to 100. To know whether the bots really visited, use `ai-traffic` with the server log.

### How do I find keyword cannibalization with Claude Code?

The `cannibalization` skill reads a Google Search Console export with query and page and lists the queries split between URLs. When the doubt is one page or two, it compares the top 10 results of both searches.

### Does the plugin send my data anywhere?

The plugin has no server and no telemetry. The scripts that work with URLs send requests to the site you name, and the `sameAs` audit also reads the linked profiles and Wikidata. What the agent reads is processed by the provider of your agent, under its terms.

### Do the skills work for sites that are not in Portuguese?

Yes. The technical, measurement and planning skills do not depend on the language of the site. Two parts are specific to Brazilian Portuguese, `pt-br-prose-lint` and the filler lists of `geo-lint`, and `brazil-compliance` covers only Brazilian rules.

### Can these skills guarantee citations in ChatGPT or Google AI Overviews?

No. No tool can guarantee a citation or a position. The checks remove known obstacles, such as a blocked crawler or a `nosnippet` directive, and `ai-visibility-measure` records what the assistants answered over time.

## Limitations

- It does not promise positions on Google or citations by AI systems. The checks remove known obstacles and describe what was measured.
- It does not write your content. The skills review, measure and plan.
- It does not call a paid API. One optional flag (`serp_overlap.py --fetch`) uses a search API key if you have one.
- `brazil-compliance` is a content check with the official source for each rule. It is not legal advice.
- The scripts read the HTML that the server sends and do not run JavaScript.
- Pixel widths are estimates, and Google can rewrite any title or description.

## Related repositories

- [seo-geo-toolkit](https://github.com/LucasFerrazSEO/seo-geo-toolkit): 19 of these checks as a Python package, with a command line and an MCP server;
- [topical-map-seo-geo](https://github.com/LucasFerrazSEO/topical-map-seo-geo): method, file format and examples behind the `topical-map` skill;
- [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol): how to measure citations by AI systems;
- [ai-recommendation-benchmark-brazil](https://github.com/LucasFerrazSEO/ai-recommendation-benchmark-brazil): open data on who AI assistants recommend in Brazil, by market and date;
- [ai-readiness-check](https://github.com/LucasFerrazSEO/ai-readiness-check): the technical score as a standalone tool;
- [ai-bots-list](https://github.com/LucasFerrazSEO/ai-bots-list): versioned list of AI crawlers with sources;
- [gsc-cannibalization-finder](https://github.com/LucasFerrazSEO/gsc-cannibalization-finder): the Search Console check as a standalone tool;
- [website-seo-geo-checklists](https://github.com/LucasFerrazSEO/website-seo-geo-checklists): the checklists behind the `website-checklists` skill.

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

## Author

[Lucas Ferraz](https://lucasferraz.com) is an SEO, website development and Generative Engine Optimization specialist and the founder of [Lucas Ferraz SEO](https://lucasferrazseo.com). ORCID: [0009-0004-1265-7226](https://orcid.org/0009-0004-1265-7226).

## License

Code and JSON-LD templates: [MIT](LICENSE). Data and text (`*.json` under `data/`, `ai_bots.json`, the measurement protocol, the topical map specification, the international guide, the checklists and the working documents): [CC BY 4.0](LICENSE-DATA).
