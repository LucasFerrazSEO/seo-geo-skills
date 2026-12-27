---
name: quality-rater
description: Rate a page or a whole website against Google's Search Quality Rater Guidelines (Page Quality, E-E-A-T, YMYL and, with a query, Needs Met). Use when the user asks to evaluate, score, audit or diagnose the quality of a URL or a site "like a quality rater", "by the QRG" or "by E-E-A-T", or to find the low quality pages of a site. Measurement and rating rules run in Python; the model only answers a closed rubric of one line per page. Does not write or rewrite content and does not predict rankings.
license: MIT
---

# Quality rater

Criteria: Search Quality Rater Guidelines, version of 11 September 2025. The code measures and decides; you judge only what requires reading. Never open the page by fetch or browser to judge it: read the sheet the tool prints. Never give the rating from your head: `rate` gives it.

`QR` = `python <directory of this SKILL.md>/scripts/qr.py`. Always use the same `--out` (default `_qr`). Default locale `pt-BR`; pass `--locale en-US` (or another) for pages in other languages.

Dependencies: `beautifulsoup4`; `requests` is used when installed.

The reports and sheets are in English; deliver the summary in the user's language. The former Portuguese command and flag names still work as aliases.

## One page

1. `QR collect --url URL [--query "term"] [--locale pt-BR] --out DIR`. For a page that depends on JavaScript or blocks robots, export the DOM in the browser and use `--html file --url URL`. `--query` applies only to the pages of that run; collecting a page again with another query discards its old answer.
2. `QR rubric` once per session.
3. `QR sheet ID`, then answer with `QR answer ID "k=v ... | note"`. A refused answer comes back with the reason: correct it and send again.
4. `QR rate ID` and deliver the path of `report.html` (the `.md` beside it is the text version) with the rating line. Do not repeat the report in the chat.

## Whole site

1. `QR collect --site domain [--max N] [--delay 1.2]` (or `--sitemap URL`, or `--list file.txt`). No tokens per page; a new run collects only what changed.
2. `QR triage`: a table of every page from code alone (`triage.csv`) and the list `judge (ids)`: the highest risk page and the typical page of each URL group, plus the high risk ones.
3. Judge only that list (steps 2 and 3 of "One page"). For a large batch, write `ID: k=v ...` one per line in a file and run `QR answer --from file`. Above 10 pages, delegate in batches of 8 to a subagent on the cheapest model, which runs `sheet` and `answer` and returns only the `ok` lines.
4. `QR rate --all` and `QR report`. Deliver `site-report.html` (it links to the report of each judged page) and `triage.csv`.

## Reputation (once per domain)

A mandatory step of the guidelines (section 3.3) that cannot come from the page itself. The report lists the searches to run (written for Brazilian Portuguese results; translate the review and complaint terms for other locales). Run them with the search tool available, read only results from outside the site and record:

`QR reputation --level very-negative|negative|mixed|no-information|positive|very-positive --sources "url1; url2"`

No information is neutral. Without this step the rating is marked provisional. Then run `QR rate` again.

## How to judge

- Only what the sheet shows. A measured fact (lines starting with `F:`) outweighs an impression.
- A typical page is the middle level. A high level needs evidence in the text; when in doubt between two levels, choose the lower.
- A reading you are not sure of takes `?`. A flag only with a passage that supports it.
- YMYL raises the bar for trust and accuracy. Ads, affiliate links and use of AI are not defects by themselves: the defect is getting in the way of the content or adding nothing.
- Normal promotion of a company on the company's own page is not exaggeration.

## Limits that go in the report

Reputation, the author's real credentials, originality against the rest of the web, layout and ads as the user sees them, expired domains and site reputation abuse cannot be measured from the page. The report lists what to confirm by hand. The rating measures adherence to the guidelines; Google states that rater scores are not a direct ranking signal.

Rule details and sources: `references/rules.md` (read only if a rating is contested).
