---
name: ai-visibility-measure
description: Measure whether AI assistants cite or recommend a brand, with a reproducible manual protocol. Use when the user asks how to track brand mentions in ChatGPT, Claude, Gemini, Perplexity or Google AI Mode, wants an AI share of voice baseline, needs a prompt set for a niche, or wants rounds of answers logged and compared over time. The skill plans the measurement and logs what was observed. It never fabricates an AI answer and never simulates one assistant from inside another.
license: MIT
---

# AI visibility measurement

`S` = `python <directory of this SKILL.md>/scripts`

Files in this skill:

- `references/PROTOCOL.md`: the open measurement protocol (also in `PROTOCOL.pt-BR.md`). Read it before the first measurement of a project.
- `templates/prompt-set-template.md`, `templates/rounds-template.csv`: blank prompt set and round sheet.
- `data/prompts.json`: 374 prompts in Portuguese, English and Spanish, for 25 niches, by intent (`descoberta`, `comparacao`, `local`, `preco`, `reputacao`, `entidade`, `fonte`) and by what each one measures (`recommendation`, `entity`, `source`). Markers such as `{cidade}` are filled by you.

## Ground rules

- An answer enters the log only if it was read in the real product, on a known date, by the user or by a tool that actually queried that product. Your own answer to a prompt is not a measurement of any assistant, including the one you run on.
- One round is one observation. Answers vary between runs: never report a rate from a single round, and always state how many rounds there are.
- Record the surface, the model shown by the product, logged in or not, and the location. A change in any of them starts a new series.
- Not measured is written `n/a`. Never fill a gap with an estimate.
- Share of voice describes the rounds you ran. It does not predict the next answer and it is not a ranking position.

## Steps

### 1. Define the measurement

Write down, and confirm with the user: the brand and its accepted spellings, the comparison set (the brands a customer would consider), the market and language, and the surfaces to measure.

### 2. Build the prompt set

Filter `data/prompts.json` by `niche` and pick prompts across intents, so that the set is not made only of prompts the brand already wins. Fill the markers. Add the questions real customers ask, if the user has them. Keep between 8 and 20 prompts and freeze the set: a changed prompt is a new prompt with a new id. Save it from `templates/prompt-set-template.md`.

### 3. Run the rounds

The user (or a browser or API tool the user authorized) sends each prompt in a new conversation, with memory and personalization off where the product allows. Save the full answer and the cited links.

### 4. Log

```
S/citation_round_logger.py --file rounds.json log --assistant chatgpt --prompt "exact prompt" --brand "Brand A" --position 1 --brand "Brand B" --position 3
S/citation_round_logger.py --file rounds.json log --assistant gemini --prompt "exact prompt" --brand "Brand A" --absent
```

Repeat `--brand` and `--position` in the same order for each brand of the comparison set that appeared. `--absent` records that none of them appeared.

### 5. Summarize

```
S/citation_round_logger.py --file rounds.json report
```

Report per surface: rounds run, rounds where the brand appeared, the brands that appeared most, and the prompts where the brand never appeared. Keep recommendation ("who should I hire") separate from source ("which page was linked"): they are different outcomes.

### 6. Compare over time

Use the same frozen set at a fixed interval. When reporting a change, list what else changed in the period (model version, the page itself, new competitors). With few rounds, describe the change and do not call it a trend.
