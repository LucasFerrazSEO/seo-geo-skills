---
name: cannibalization
description: Find and resolve keyword cannibalization with data instead of opinion. Use when the user asks whether two pages compete for the same query, wants a Google Search Console export checked for queries split across URLs, asks if two keywords need one page or two, or wants to know which page type the results of a search favor. The scripts compute; you propose the decision. Do not use to estimate search volume.
license: MIT
---

# Cannibalization

`S` = `python <directory of this SKILL.md>/scripts`

All three scripts use only the standard library. Sample inputs are in `examples/`.

## Ground rules

- Two URLs with impressions for the same query is a signal, not a verdict. Before proposing a merge, open both pages and compare the goal each one serves.
- Never recommend deleting or redirecting a page from the numbers alone. State what the page receives today (clicks, impressions) and what would be lost.
- A result page read today describes today. Always report the date of the data.
- Never promise a position after a merge.

## 1. Queries split inside your site

Ask the user for a Search Console export with query and page in the same row (Performance, with both dimensions, or the API). Then:

```
S/gsc_cannibalization_finder.py export.csv --brand "brand,brand name" --csv out.csv
```

- `--min-impressions 10`: minimum impressions for a URL to count on a query.
- `--share 20`: minimum share of the second URL, in percent, for `HIGH` severity.
- `--brand`: comma-separated brand terms; queries that contain them are left out.
- `--decimal auto|comma|dot`, `--top N`, `--json file`, `--strict`.

Try it: `S/gsc_cannibalization_finder.py examples/gsc-export-example.csv`

## 2. One page or two

Compare the organic top 10 of each search. Input is one JSON file per search with the result URLs (see `examples/busca-a.json`).

```
S/serp_overlap.py a.json b.json c.json --min-shared 4
```

Searches that share at least `--min-shared` URLs are grouped: the engine already answers them with the same pages, so one page tends to serve both. `--fetch` collects the results through an API and needs `SERPER_API_KEY`; without it, build the JSON from results you read yourself.

## 3. Which page type the search favors

```
S/serp_dominant_type.py serp.json
```

Proposes the dominant type in the top 10 (service, post, guide, list, tool and others). When your page is of another type, say so before proposing any text change.

## Decision and report

For each conflicting pair, pick one and write the reason:

| Situation | Decision |
|---|---|
| same goal, same page type | merge into the URL with more clicks; redirect the other |
| same goal, different depth | keep one as owner; the other links to it with the query as anchor and drops the term from title and H1 |
| different goals, shared words | keep both; differentiate title, H1 and opening paragraph |
| overlap below the threshold and different page types | not cannibalization; keep |

Deliver the table of pairs with the numbers printed by the scripts, the decision and what to check again in four weeks.
