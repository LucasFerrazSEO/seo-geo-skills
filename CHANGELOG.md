# Changelog

## 1.0.1

- `ai-visibility-measure` ships version 2.0.0 of the GEO Measurement Protocol. The `stable` label now requires all valid rounds, at least three, to agree, and a change between waves is reported only when the 95% interval of the difference excludes zero. Labels and change statements made with the earlier version should be recalculated from the round log.

## 1.0.0

First release. Script messages, `--help`, exported files and reports in English; the Portuguese option and command names of the source scripts work as aliases. Sixteen skills:

- `geo-lint`, `ai-readiness`, `schema-graph`, `cannibalization`, `site-structure`, `ai-visibility-measure`, `ai-traffic`, `snippet-check`, `local-seo`, `international-seo`, `backlink-types`, `website-checklists`, `topical-map`, `pt-br-prose-lint` and `brazil-compliance`, built on scripts and data from 39 open repositories at github.com/LucasFerrazSEO.
- `quality-rater`, published here for the first time.

Fixed against the source scripts:

- `jsonld_graph_check.py` reads `.jsonld` files; before, it answered "no JSON-LD block found". The 47 templates pass with no error.
- Pages served without a charset in the HTTP header keep their accents in `internal_link_audit.py`, `entity_sameas_check.py` and `page_to_ai_markdown.py`. `sitemap_similarity_check.py`, `sitemap_lastmod_audit.py` and `qr.py` now read the charset declared in the page instead of guessing it.
- `internal_link_audit.py` stops with exit code 2 and the reason when it cannot read the start page; before, it printed a clean report. It reads `.xml.gz` sitemaps, no longer counts the images of a sitemap (`image:loc`) as pages and skips malformed URLs instead of crashing.
- `citation_round_logger.py log` with `--brand` and neither `--position` nor `--absent` stops with a clear message and writes nothing. `--position` together with `--absent` is refused.
- `qr.py triage` on a folder with no collected page asks for `collect` instead of crashing. `--query` applies only to the pages of that run, and a new query on a collected page discards its old answer.
