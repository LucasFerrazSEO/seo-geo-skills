---
name: pt-br-prose-lint
description: Lint Brazilian Portuguese copy for structural patterns that make a text read as machine-written, and report keyword density with the most frequent bigrams and trigrams. Use when the user writes or reviews content in Portuguese (pt-BR) and asks if it sounds generic, robotic or "like AI", wants clichés and empty constructions found, or wants to check keyword density and repetition before publishing. The scripts find the patterns; you rewrite only what was flagged. Do not use on English text.
license: MIT
---

# pt-BR prose lint

`S` = `python <directory of this SKILL.md>/scripts`

Standard library only. No network.

## Ground rules

- These are editorial checks about how a text reads. They do not detect who or what wrote it, and you must not say they do.
- Rewrite only the flagged sentence. Keep every fact, number, name and quotation exactly as it is.
- A fix that swaps one cliché for another is not a fix. Replace the construction with the concrete information it was hiding; if there is none, cut the sentence.
- Keyword density is a description of the text. There is no target percentage: never tell the user that a density "ranks".

## 1. Structural patterns

```
S/ai_prose_patterns_pt.py text.md
S/ai_prose_patterns_pt.py --texto "Qual é o segredo? Planejamento."
```

Six patterns, each printed with the count and one example from the text:

| Pattern | Example | Fix |
|---|---|---|
| rhetorical question answered at once | "Qual é o segredo? Planejamento." | state the answer as a sentence |
| negative listing | "Não é X. Não é Y. É Z." | say what it is, once |
| analysis gerund at the end | ", reforçando a importância de..." | end the sentence at the fact, or give the consequence with a subject and a verb |
| false range | "de pequenas lojas a grandes redes" | name who it actually applies to |
| self-certified candor | "A verdade é que" | delete the opener |
| dramatic fragmentation | "Foi rápido. Foi simples. Foi barato." | one sentence with the three facts |

Try it: `S/ai_prose_patterns_pt.py examples/texto-exemplo.md` (flags) and `examples/texto-limpo.md` (clean).

## 2. Density and repetition

```
S/keyword_density_report.py text.txt --kw "criação de sites" --top 10
```

Prints the word count, the exact-phrase density of the keyword and the top bigrams and trigrams. Use the n-gram list to find a phrase repeated out of habit. The note the script prints above 2% is an editorial default for repetition, not a number used by any search engine.

## 3. Report

Show each flagged sentence, the pattern and the rewritten sentence. After editing, run the first script again and report the new count. If the user only asked for a check, stop at the table and do not edit the file.
