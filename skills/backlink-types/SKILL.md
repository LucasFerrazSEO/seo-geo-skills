---
name: backlink-types
description: Classify backlinks and brand mentions by who speaks, the rel attribute they need, what they can do for SEO and GEO, and their risk under Google's spam policies. Use when the user asks if a type of link is safe or worth it (guest post, sponsored post, directory, press release, footer credit, affiliate, link insertion, PBN, forum comment, unlinked mention), which rel to use (sponsored, ugc, nofollow), or wants a list of links or a link building proposal reviewed. Do not use to find prospects or to buy links.
license: MIT
---

# Backlink types

`data/backlinks.json`, in English, Portuguese and Spanish, with a `checked` date:

- `types[]`: 29 types, each with `voice`, `rel`, `seo`, `geo`, `what`, `rule` and `refs`.
- `voices`: `independent`, `arranged`, `self`, `manipulated`.
- `rels`: `none`, `sponsored`, `ugc`, `nofollow`, `depends`, `na`.
- `seo`: `signal`, `hint`, `indirect`, `risk`. `geo`: `corroborates`, `repeats`, `mixed`, `risk`.
- `evidence[]`: studies with their finding. `sources[]`: the 22 documents behind the `refs`, with URL and date.

List the types:

```
python -c "import json;d=json.load(open('data/backlinks.json',encoding='utf-8'));[print(t['id'],t['voice'],'/'.join(t['rel']),t['seo'],t['geo'],sep=' | ') for t in d['types']]"
```

## Ground rules

- Classify only with the types in the file. If a link fits none, describe it and say so.
- Support each rule with its source from `sources[]`. Studies are correlations: never turn one into a cause or a promise.
- Never recommend a type whose `voice` is `manipulated`, never help hide a paid link, and never suggest leaving out `sponsored` on a paid one.
- Do not judge a link by a third-party authority score alone.

## Steps

### One type of link

Find the type and answer in this order: who is speaking (`voice`), which `rel` it needs, what it can do for search and for AI answers, the rule, the source.

### A list of links or a proposal

1. For each link ask or check: was there payment, product, exchange or a condition? Who wrote the text? Does the page exist for readers? A list of URLs alone does not answer this; mark as "to confirm" what you cannot know.
2. Classify each one and build the table: link, type, current `rel`, required `rel`, risk, action.
3. Order: links with risk first, then missing attributes, then the opportunities with an `independent` voice.

Actions are: keep, add the attribute, ask for removal, or stop buying. Mention disavow only for a manual action or a large set of manipulated links the user cannot remove, as Google's documentation describes.

### What to pursue

Prefer types with `voice` `independent` and `geo` `corroborates`: other people stating facts about the brand. For each one, name what the user has that deserves the mention (data, a tool, an expert, a case with permission). If there is nothing yet, that is the first task.
