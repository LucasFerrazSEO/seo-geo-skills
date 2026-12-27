---
name: brazil-compliance
description: Check marketing copy and websites against Brazilian advertising and website rules, with the official norm for each rule. Use when the content is for Brazil and involves a regulated profession (lawyers under OAB, doctors under CFM, dentists, psychologists, nutritionists, accountants, real estate brokers, veterinarians, physiotherapists, engineers, architects), a regulated sector (medicines, health products, cosmetics, food, alcohol, tobacco, betting, investments, credit, insurance, health plans) or the legal items a Brazilian business website must show (e-commerce decree, consumer code, LGPD). Also use for questions such as "can a doctor post before and after photos in Brazil" or "what must a Brazilian online store show in the footer". Not legal advice.
license: MIT
---

# Brazil compliance

Three datasets in `data/`, in English, Portuguese and Spanish. Each rule points to the official norm and carries the date it was checked.

| File | Content |
|---|---|
| `data/professions.json` | 11 professional councils (`councils[]`): OAB, CFM, CFO, CFP, CFN, CFC, COFECI, CFMV, COFFITO, CONFEA, CAU/BR. Each with `norms[]` (title, url, scope), `rules{}` by topic and `seo_notes[]`. |
| `data/sectors.json` | 14 regulated sectors (`sectors[]`): CONAR general code, ANVISA medicines, health products, cosmetics and food, infant formula (NBCAL), alcohol, tobacco, pesticides, betting, CVM investments, consumer credit, insurance, health plans. Same shape, plus `regulator`, `kind` and `covers`. |
| `data/website-obligations.json` | 39 `requirements[]` for a business website, each with `norm`, `article`, `applies_to` (see `audiences{}`) and `on_site` (what must appear). 14 `norms[]` with URL. |

Topics in `rules{}`: `testimonials`, `before_after`, `prices`, `guarantee`, `paid_ads`, `reviews`, `content`, and `registration` (professions) or `disclosures` (sectors). `excluded[]` lists what was left out of each dataset and why.

## Ground rules

- Answer only from the data files. If the profession, sector or question is not there, say it is not covered. Do not complete a rule from memory.
- Always give the norm title, the URL and the `checked` date with each rule. Norms change: tell the user to confirm the current text at the URL before publishing.
- This is a content check, not legal advice. For a borderline case, say that the council, the regulator or a lawyer decides.
- Do not soften a prohibition to make the copy work. Rewrite the copy.

## Steps

### 1. Identify what applies

From the business and the piece: which council (profession), which sector, and which audiences of `website-obligations.json` (`all_sites`, `consumer_sales`, `personal_data`, `online_service`, `regulated_sac`, `public_sector`). More than one can apply at once: a clinic that sells online is under CFM, the e-commerce decree and LGPD.

Read only the entries you need, for example:

```
python -c "import json;d=json.load(open('data/professions.json',encoding='utf-8'));c=[x for x in d['councils'] if x['id']=='cfm'][0];print(json.dumps(c['rules'],ensure_ascii=False,indent=1))"
```

### 2. Check the piece

Go through the text, the images and the calls to action against each topic of `rules{}`. Typical findings: patient or client testimonial, before and after image, price or discount in an ad, promised result, sensational headline, missing registration number, missing mandatory warning.

### 3. Check the site (when asked)

For each requirement whose `applies_to` matches, say whether the item in `on_site` is present, where it should be, and the article.

### 4. Report

| Passage or item | Rule | Norm (with URL and checked date) | What to change |
|---|---|---|---|

Then the rewritten passages. End with what the data does not cover and what needs confirmation from the council or regulator. Use `seo_notes[]` to add what the rule means for content and search (for example, what may appear in a business profile or in review replies).
