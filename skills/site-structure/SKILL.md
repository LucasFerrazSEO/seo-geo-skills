---
name: site-structure
description: Audit internal links and XML sitemaps of a website by crawling it politely. Use when the user asks for orphan pages, click depth, generic or conflicting anchor text, pages with few internal links, sitemap lastmod values that look fake or stale, or near-duplicate pages and repeated sections across a sitemap (doorway and thin location pages). The scripts crawl and compute; you prioritize. Do not use on sites the user did not ask about.
license: MIT
---

# Site structure

`S` = `python <directory of this SKILL.md>/scripts`

Dependencies: `requests` for all three; `beautifulsoup4` and `lxml` for the link audit and the similarity check. `--semantic` in the similarity check is optional and needs `sentence-transformers`.

## Ground rules

- These tools make real requests. Keep the default delay of one second, respect `--max-urls`, and run them only on the user's site or one they named.
- Every threshold is a default you can change. Never present one as a limit used by Google.
- Similar pages are not a penalty by themselves. Report the similarity and what differs; the decision to merge needs the traffic of each page.

## 1. Internal links

```
S/internal_link_audit.py https://example.com --sitemap https://example.com/sitemap.xml --csv links.csv
```

Reports orphan pages (in the sitemap, with no internal link), click depth, pages below `--min-inlinks`, generic anchors, the same anchor pointing to different URLs and link status. `--body-only` builds the graph only from links in the main content, which shows what the menu and footer hide. `--max-urls 300`, `--max-depth`, `--trailing-slash keep|add|remove`, `--json`, `--strict`.

Exit code 2 with "could not read the start page" means nothing was audited: give the user the reason printed and do not report the site as clean. A `warning: sitemap ...` line means the orphan list is missing or incomplete.

## 2. Sitemap lastmod

```
S/sitemap_lastmod_audit.py https://example.com/sitemap.xml --verify --sample 20
S/sitemap_lastmod_audit.py --file examples/sitemap-exemplo.xml
```

Flags invalid or future dates, missing `lastmod` and many URLs sharing the same value (`--same-ratio 0.5`, a sign of build-time dates). `--verify` downloads a sample and compares the declared date with the page (`--tolerance-days`). Accepts a sitemap, a sitemap index, `.xml.gz` or a `robots.txt`.

## 3. Near-duplicate pages

```
S/sitemap_similarity_check.py https://example.com/sitemap.xml --lang en --include /locations/ --csv dup.csv
```

Compares pages at three levels: whole page, section by section and title/H1, after removing the template text shared by the site. `--threshold`, `--section-threshold`, `--title-threshold`, `--by-h3`, `--min-words`, `--html-dir folder` for local files, `--urls file.txt` for a list, `--lang pt|en`.

## Report

Three lists, each ordered by impact:

1. Pages that cannot be reached: orphans and depth above four clicks.
2. Signals that mislead: anchors in conflict, generic anchors on important pages, false `lastmod`.
3. Groups of near-duplicate pages, with the sections that repeat and what is unique in each.

For each item give the URL, the number printed by the script and one action. Do not propose removing a page without asking for its traffic first.
