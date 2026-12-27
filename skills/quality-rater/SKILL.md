---
name: quality-rater
description: Rate a page or a whole website against Google's Search Quality Rater Guidelines (Page Quality, E-E-A-T, YMYL and, with a query, Needs Met). Use when the user asks to evaluate, score, audit or diagnose the quality of a URL or a site "like a quality rater", "by the QRG" or "by E-E-A-T", or to find the low quality pages of a site. Measurement and rating rules run in Python; the model only answers a closed rubric of one line per page. Does not write or rewrite content and does not predict rankings.
license: MIT
---

# Quality rater

Criteria: Search Quality Rater Guidelines, version of 11 September 2025. The code measures and decides; you judge only what requires reading. Never open the page by fetch or browser to judge it: read the sheet the tool prints. Never give the rating from your head: `notar` gives it.

`QR` = `python <directory of this SKILL.md>/scripts/qr.py`. Always use the same `--out` (default `_qr`). Default locale `pt-BR`; pass `--locale en-US` (or another) for pages in other languages.

Dependencies: `beautifulsoup4`; `requests` is used when installed.

Command names, sheets and reports are in Brazilian Portuguese (`coletar` = collect, `ficha` = sheet, `responder` = answer, `notar` = rate, `triagem` = triage, `relatorio` = report, `reputacao` = reputation). Deliver the summary to the user in the user's language.

## One page

1. `QR coletar --url URL [--query "term"] [--locale pt-BR] --out DIR`. For a page that depends on JavaScript or blocks robots, export the DOM in the browser and use `--html file --url URL`.
2. `QR rubric` once per session.
3. `QR ficha ID`, then answer with `QR responder ID "k=v ... | note"`. A refused answer comes back with the reason: correct it and send again.
4. `QR notar ID` and deliver the path of `relatorio.html` (the `.md` beside it is the text version) with the rating line. Do not repeat the report in the chat.

## Whole site

1. `QR coletar --site domain [--max N] [--pausa 1.2]` (or `--sitemap URL`, or `--lista file.txt`). No tokens per page; a new run collects only what changed.
2. `QR triagem`: a table of every page from code alone (`triagem.csv`) and the list `julgar (ids)`: the highest risk page and the typical page of each URL group, plus the high risk ones.
3. Judge only that list (steps 2 and 3 of "One page"). For a large batch, write `ID: k=v ...` one per line in a file and run `QR responder --de file`. Above 10 pages, delegate in batches of 8 to a subagent on the cheapest model, which runs `ficha` and `responder` and returns only the `ok` lines.
4. `QR notar --todas` and `QR relatorio`. Deliver `relatorio-site.html` (it links to the report of each judged page) and `triagem.csv`.

## Reputation (once per domain)

A mandatory step of the guidelines (section 3.3) that cannot come from the page itself. The report lists the searches to run. Run them with the search tool available, read only results from outside the site and record:

`QR reputacao --nivel muito-negativa|negativa|mista|sem-informacao|positiva|muito-positiva --fontes "url1; url2"`

No information is neutral. Without this step the rating is marked provisional. Then run `QR notar` again.

## How to judge

- Only what the sheet shows. A measured fact (lines starting with `F:`) outweighs an impression.
- A typical page is the middle level. A high level needs evidence in the text; in doubt between two levels, the lower.
- A reading you are not sure of takes `?`. A flag only with a passage that supports it.
- YMYL raises the bar for trust and accuracy. Ads, affiliate links and use of AI are not defects by themselves: the defect is getting in the way of the content or adding nothing.
- Normal promotion of a company on the company's own page is not exaggeration.

## Limits that go in the report

Reputation, the author's real credentials, originality against the rest of the web, layout and ads as the user sees them, expired domains and site reputation abuse cannot be measured from the page. The report lists what to confirm by hand. The rating measures adherence to the guidelines; Google states that rater scores are not a direct ranking signal.

Rule details and sources: `references/regras.md` (read only if a rating is contested).
