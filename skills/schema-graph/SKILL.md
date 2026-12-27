---
name: schema-graph
description: Validate and build Schema.org JSON-LD as one connected @graph. Use when the user wants structured data reviewed for missing or duplicated @id, dangling references and isolated nodes, wants the sameAs of an Organization or Person audited (dead profiles, redirects, Wikidata mismatch), or needs a complete JSON-LD starting point for a Brazilian local business, clinic, law firm, accounting firm, real estate agency, agency, blog or news site, or an international template for a store, product, course, event, job posting, recipe, software, video, podcast, Q&A, nonprofit or multi-location business. The scripts validate; you edit. Do not use to guess rich result eligibility.
license: MIT
---

# Schema graph

`S` = `python <directory of this SKILL.md>/scripts`
`T` = `<directory of this SKILL.md>/templates`

Dependency: `entity_sameas_check.py` needs `requests` unless run with `--offline`.

## Ground rules

- Never invent a value. A field with no real data (phone, address, opening hours, license number, rating) is removed, not filled.
- Never add `sameAs` to a profile that does not exist or does not belong to the entity. Never invent a Wikidata QID.
- Marked-up content must be visible on the page. `FAQPage`, reviews and prices that are not on the page come out.
- Structured data does not guarantee a rich result, a ranking or a citation. Do not say it does.

## Validate existing markup

```
S/jsonld_graph_check.py page.html
S/entity_sameas_check.py page.html --offline
S/entity_sameas_check.py https://example.com --json report.json
```

`jsonld_graph_check.py` takes `.html`, `.json` or `.jsonld`, one or many files, and reports missing `@id`, duplicated `@id`, references to an `@id` that no node declares, and nodes that nothing points to. `--allow-external https://schema.org` accepts an external prefix as a valid reference.

`entity_sameas_check.py` audits `Organization` and `Person` nodes: dead or redirected `sameAs` URLs, profiles that do not match the entity, a Wikidata check and `@id` consistency across pages (`--urls url1 url2 ...`). `--no-wikidata` skips the Wikidata API. `--all` also audits nodes with no `@id`.

Fix errors in this order: duplicated `@id`, dangling reference, isolated node, `sameAs`.

## Build new markup

1. Pick the closest file in `T/` (for example `clinica-medica.jsonld`, `advocacia.jsonld`, `contabilidade.jsonld`, `imobiliaria.jsonld`, `blog-de-conteudo.jsonld`, `portal-de-noticias.jsonld`). Outside Brazil, or for a type not covered there, use `T/international/`: `ecommerce/`, `education/`, `events/`, `health/`, `jobs/`, `news/`, `nonprofit/`, `page-types/` (FAQ, how-to, video, podcast, dataset, review, Q&A), `person/`, `real-estate/`, `recipes/`, `saas-software/` and `service-business/`.
2. Read `references/campos-por-segmento.md` for the fields that matter in that segment and `references/erros-comuns.md` before editing.
3. Replace every placeholder with data the user gave or that is on the site. Ask for what is missing; remove the field if there is no answer.
4. Keep one `@graph` per page. Reuse the same `@id` for the same entity across the site (`https://example.com/#organization`).
5. Run `jsonld_graph_check.py` on the result until it reports no error, then follow `references/como-validar.md`.

## Report

List what was wrong, the node and field, and the corrected JSON-LD. State what the user still has to confirm by hand: ownership of each profile in `sameAs` and the data you could not verify.
