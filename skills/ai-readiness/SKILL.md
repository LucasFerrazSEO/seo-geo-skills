---
name: ai-readiness
description: Check whether a website is technically reachable and readable by AI crawlers and AI search. Use when the user asks if GPTBot, ClaudeBot, PerplexityBot, OAI-SearchBot or Google-Extended can access a site, wants a robots.txt reviewed for AI bots, wants an llms.txt validated, asks what an AI crawler actually sees on a page, or asks for an AI search readiness score. The scripts measure; you report. Do not use to predict citations or to write content.
license: MIT
---

# AI readiness

Four tools. Two read local files, two make polite network requests with an identifiable User-Agent.

`S` = `python <directory of this SKILL.md>/scripts`

Dependencies: `ai_readiness_check.py` needs `requests`; `page_to_ai_markdown.py` needs `requests`, `beautifulsoup4`, `markdownify` and `lxml`. The other two use only the standard library.

## Ground rules

- A readiness score measures technical access. It says nothing about whether the brand is recommended. Never present it as a visibility score.
- Blocking a training crawler is a business decision, not a defect. Report it as a fact and ask before calling it a problem.
- Only run the network tools on sites the user owns or asked about. Keep the default delay.
- Script messages are in Brazilian Portuguese. Report in the user's language.

## Steps

### 1. Score the site (network)

```
S/ai_readiness_check.py https://example.com --json
```

Scores the origin from 0 to 100 on llms.txt, AI bots in robots.txt, edge probes with AI crawler User-Agents and related checks. `--no-probes` skips the probes. `--strict` exits 1 when a scored check fails. Up to 10 sites per run (`--max-urls`).

### 2. Read robots.txt against the bot list (local)

```
S/ai_bots_check.py robots.txt --caminho /blog/ --categoria busca
```

Categories: `busca` (search and answer bots), `treinamento` (training crawlers), `outros`. The list is `scripts/ai_bots.json`, each bot with operator, purpose and source. Use `-` to read from standard input.

### 3. Validate llms.txt (local)

```
S/llms_txt_lint.py llms.txt --strict
```

Checks the structure of the llmstxt.org convention: H1 title, summary blockquote, sections, link lists.

### 4. See the page as text (network)

```
S/page_to_ai_markdown.py https://example.com/page --stdout
```

Strips navigation, footer and interface and prints what remains as markdown. Use it to answer "what does a crawler that does not run JavaScript get from this page". If the main content is missing from the output, say so: it is the finding.

### 5. Report

Order: what blocks access (robots.txt, edge blocks found by the probes), what is missing from the text version, then llms.txt. For each item give the evidence line printed by the script and the change.

## Limits to state in the report

llms.txt is a community convention; no major AI provider has stated that it uses the file for ranking or citation. The probes send a bot User-Agent from your network: a firewall may treat the real crawler differently. The bot list carries the date each entry was checked; new bots appear between releases.
