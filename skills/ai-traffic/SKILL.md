---
name: ai-traffic
description: Measure AI crawler visits and AI referral traffic from files the user already has. Use when the user has a server access log and asks whether GPTBot, ClaudeBot, PerplexityBot or other AI bots visit the site and which pages they read, or has a GA4 export and asks how many sessions and conversions come from ChatGPT, Perplexity, Gemini, Copilot or Claude, or wants a GA4 channel group regex for AI traffic. The scripts count; you interpret. To check whether bots are allowed in, use ai-readiness. To check whether AI answers mention the brand, use ai-visibility-measure.
license: MIT
---

# AI traffic

`S` = `python <directory of this SKILL.md>/scripts`

Standard library only. Both scripts read local files and never call the network.

## Ground rules

- A bot hit proves that the page was requested. It does not prove that the page was used in an answer.
- AI referrals are undercounted: apps and some browsers send no referrer, and those visits land in Direct. Report the number as a floor, never as the total.
- Access logs contain IP addresses, which are personal data. Read the file locally and do not paste raw lines with visitor IPs into the report.
- A User-Agent can be forged. The log script does not verify the IP of the bot; say so when a decision depends on it.
- Always state the period and the source file.

## 1. AI crawlers in the server log

Input: Apache or Nginx access log in the combined format. Use `-` for standard input.

```
S/ai_crawler_log_parser.py access.log
S/ai_crawler_log_parser.py access.log --categoria busca --caminho-contem /blog/ --amostra 10
```

Prints, per bot, the hits, the first and last visit and sample paths, grouped by category: `busca` (search and answers), `treinamento` (training) and `outros`. If many lines are reported outside the format, the log is not in the combined format: say it and ask for the right one.

A site behind a CDN may serve cached pages without reaching the server. In that case the origin log undercounts bots; ask for the CDN log.

## 2. Visits and conversions from AI assistants

Input: CSV exported from GA4 with session source (or source / medium) and sessions, and optionally landing page and key events.

```
S/ai_referrer_report.py export.csv --top 10
S/ai_referrer_report.py --print-regex
```

- `--decimal auto|comma|dot`: number format of the export.
- `--referrers file.json`: your own list of AI domains (default `scripts/ai_referrers.json`).
- `--csv file` and `--json file` save the result; `-` prints it.
- `--print-regex` prints the expression for a custom channel group in GA4 and exits.

Try it: `S/ai_referrer_report.py examples/ga4-traffic-acquisition-example.csv` and `S/ai_crawler_log_parser.py examples/access-example.log`

## Report

1. Which AI bots visited, how often, and which pages they read most.
2. Sessions and conversions per assistant, with the share of the total in the export.
3. Pages read by bots and pages that receive AI visits, side by side when both files exist. Describe the difference and do not claim that one causes the other.
4. What the data cannot show, from the ground rules above.

With few sessions, give counts and not percentages.
