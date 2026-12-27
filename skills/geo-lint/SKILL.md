---
name: geo-lint
description: Lint a page or draft for Generative Engine Optimization (GEO) with deterministic checks. Use when the user asks whether a page can be cited by AI search (ChatGPT, Gemini, Perplexity, Claude, Google AI Overviews and AI Mode), wants a GEO or AEO check before publishing, or asks about paragraph length, self-contained passages, heading structure, FAQ versus FAQPage schema, or nosnippet directives. The scripts measure and flag; you report and propose fixes. Do not use to write the page or to predict citations.
license: MIT
---

# GEO lint

Five checks that read a local file and never call the network. The scripts decide what is flagged. You explain each flag and propose the edit.

`S` = `python <directory of this SKILL.md>/scripts`

## Ground rules

- Never state that a page will be cited or ranked. The checks remove known obstacles; they do not produce citations.
- The thresholds are editorial defaults, adjustable by flag. Never present them as numbers used by Google or by any AI system.
- Report only what a script printed. Do not add findings from your own reading under a script's name.
- Script messages are in Brazilian Portuguese. Report to the user in the user's language.

## Steps

### 1. Get the file

The checks need a local `.html` file (the citability check also takes `.md` and `.txt`). If the user gave a URL, save the rendered HTML first. If the page depends on JavaScript, ask for the DOM exported from the browser.

### 2. Run the five checks

```
S/citability_lint.py page.html
S/chunk_boundary_lint.py page.html
S/heading_structure_lint.py page.html
S/faq_schema_parity_check.py page.html
S/anti_citation_directives_check.py page.html
```

| Script | What it flags |
|---|---|
| `citability_lint.py` | paragraphs outside the word range (`--min-words` 40, `--max-words` 170), vague openings, numbers with no source nearby, filler phrases. `--sem-contracoes` adds colloquial contractions in Portuguese. `--termos-extra file.txt` adds your own filler list. |
| `chunk_boundary_lint.py` | first paragraph of an H2 or H3 section that does not stand on its own outside the page (opens with a pronoun or a reference to the section above). |
| `heading_structure_lint.py` | skipped levels, missing or repeated H1, empty headings. `--sem-h1` for fragments that must not carry an H1. |
| `faq_schema_parity_check.py` | questions visible on the page and missing from `FAQPage`, and the reverse. `--marcador-faq "FAQ,Perguntas frequentes"` sets the headings that open the visible FAQ. |
| `anti_citation_directives_check.py` | `nosnippet`, `max-snippet:0`, `noarchive` and `data-nosnippet`. Pass `--header "<value>"` when you already have the `X-Robots-Tag` header. |

Add `--strict` where available to get exit code 1 on any warning (useful in CI).

### 3. Report

One table: check, flag, where (quote the passage), proposed edit. Order by what blocks reading by a machine first: directives, then FAQ parity, then headings, then chunk boundaries, then citability.

Do not rewrite the page unless the user asks. When asked, change only the flagged passages and run the checks again.

## Limits to state in the report

The citability heuristics were written for Brazilian Portuguese; on other languages the length and structure checks still apply and the filler lists do not. No check reads the page as rendered by a crawler: for that, use the `ai-readiness` skill.
