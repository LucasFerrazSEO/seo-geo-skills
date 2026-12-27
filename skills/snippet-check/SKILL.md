---
name: snippet-check
description: Check how a page may look in Google results and when shared. Use when the user asks if a title tag or meta description will be cut off, wants pixel width instead of character count, compares title options by length, or asks whether the og:image of a URL exists and is large enough for social sharing. The scripts measure pixels; you propose shorter options. Do not use to predict click-through rate or rankings.
license: MIT
---

# Snippet check

`S` = `python <directory of this SKILL.md>/scripts`

Standard library only.

## Ground rules

- The width is an estimate from Arial metrics against reference limits. Google publishes no fixed limit and can rewrite any title or description. Say "likely to fit" or "likely to be cut".
- Fitting does not improve a ranking. Do not say it does.
- When shortening, keep the term the page is found for and every fact. Do not add a claim that is not on the page.

## Title and description (offline)

```
S/snippet_pixel_measure.py --title "Title of the page" --meta "Meta description of the page"
S/snippet_pixel_measure.py --title "Title of the page" --mobile
```

Prints characters, estimated pixels and the percentage of the reference limit. Run it for desktop and for `--mobile`, because the limits differ. For several options, run each one and compare in a table.

## Share image (network)

```
S/og_image_check.py https://example.com/page --min-width 1200
```

Reads the page, finds `og:image`, checks that the file answers and measures the real width and height. Only run it on URLs the user gave.

## Report

| Item | Current | Measured | Status | Proposal |
|---|---|---|---|---|

Measure every proposal with the script before showing it. If the page already has search traffic, tell the user that changing the title is a trade-off and suggest noting the date of the change.
