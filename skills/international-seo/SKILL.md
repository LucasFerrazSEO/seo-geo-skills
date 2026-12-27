---
name: international-seo
description: Plan or review a website in more than one language or country. Use when the user asks about hreflang, x-default, canonical between translations, choosing between subfolder, subdomain and country domain, URL patterns such as /us/ or /es/, redirects by language or location, translated content, or how AI search treats several language versions. Includes 16 cases with their type of evidence and the URL structure of 14 large sites. Do not use for single-language sites.
license: MIT
---

# International SEO

- `references/guide.md`: the full guide (language or country, URL structure, hreflang, canonical, x-default, redirects, translation, GEO in several languages, migration, measurement, checklist, FAQ, official sources). Read the section you need.
- `data/cases.json`: 16 `cases[]` with `evidence` (`controlled`, `observational`, `academic`, `survey`, `self-reported`), `outcome`, `finding` and `limit`, and 4 `unconfirmed[]` claims that did not hold up when the source was read.
- `data/url-structures.json`: URL structure of 14 well known sites, a convenience sample read on the `checked` date.
- `examples/`: correct `head.html`, `sitemap.xml`, `http-header.txt` and `article.jsonld`.

## Ground rules

- hreflang selects which version to show. It does not raise a ranking. Do not say it does.
- When citing a case, give its type of evidence and its limit. An observational case does not prove cause.
- What large sites do is a description, not a recommendation.
- Do not repeat a claim listed in `unconfirmed[]`.
- Check the live HTML before stating that a tag is present or missing.

## Planning a new structure

1. Ask: which languages, which countries, whether price, currency, product or legal terms change by country, and who maintains each version.
2. Decide language or country targeting (guide, "Language or country"). If only the language changes, target the language.
3. Choose the URL structure with the trade-offs in the guide. Keep one pattern for the whole site.
4. Write the hreflang set for one page as a model, from `examples/head.html` or `examples/sitemap.xml`. Use one method, not all three.
5. List what each version needs beyond translation: title, internal links, structured data (`inLanguage`), currency and contact.

## Reviewing an existing site

For a sample of pages of each template, in every version, check:

1. each version lists itself and all the others, with the same set on every page (return links);
2. codes are valid: ISO 639-1 language, optional ISO 3166-1 region (`en-GB`, not `en-UK`);
3. hreflang URLs are absolute, answer 200, are indexable and are the canonical ones;
4. the canonical points to the page itself and not to the original language;
5. `x-default` exists where there is a language selector or a fallback;
6. no forced redirect by IP or browser language keeps a crawler away from a version.

Report: page, version, what is wrong, the corrected tags. Errors that repeat in the template come first, since one fix solves them all.
