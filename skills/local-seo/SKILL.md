---
name: local-seo
description: Plan local SEO with checked data - business directories for NAP citations in 14 countries, Google Business Profile limits and rules field by field, and review policies by platform. Use when the user asks where to list a local business, wants a citation plan for a country or niche, asks for the character limit or the rules of a Google Business Profile field, needs to know why a profile may be suspended, or asks whether it is allowed to pay for, reward, filter or contest reviews on Google, Tripadvisor, Booking, Trustpilot, Reclame AQUI and others. Do not use to create listings or to write fake reviews.
license: MIT
---

# Local SEO

Three datasets in `data/`, in English, Portuguese and Spanish, each with a `checked` date.

| File | Content |
|---|---|
| `data/directories.json` | 326 `directories[]` with `url`, `country`, `group` (`general` or `niche`), `category`, `pricing`, `listing` (`manual`, `claim`, `official`, `automatic`, `editorial`), `priority` (1 is first) and `notes`. `excluded[]` lists 27 left out and why. |
| `data/business-profile-fields.json` | 26 `fields[]` of the Google Business Profile with `limit`, `format`, `forbidden`, `recommendations` and the official `help` page. `excluded[]` lists limits that circulate without an official source. |
| `data/review-policies.json` | 11 `platforms[]` with `policies`, `rules` by topic (`paid`, `incentive`, `conflict`, `selective`, `owner_reply`), how to `report`, `penalties`, and 6 Brazilian `law[]` items. |

Countries: BR, US, GB, CA, DE, FR, ES, IT, PT, JP, MX, AR, CL, PY, plus international (`INTL`). The review platforms were read from the Brazilian market.

## Ground rules

- Answer only from the files. If a country, field or platform is not there, say it is not covered.
- Give the official URL and the `checked` date with each rule. Limits and policies change: tell the user to confirm before acting.
- Never help to buy, trade, script or filter reviews, or to register an address where the business does not operate.
- Name, address and phone must be the real ones and the same everywhere. Ask for them; never fill them in.
- A listing does not guarantee a position on the map or a mention by an AI system.

## Citation plan

1. Ask for country, city, niche and whether customers visit the business or it serves them on site.
2. Filter `directories.json` by country (plus `INTL`), then by `priority`:

```
python -c "import json;d=json.load(open('data/directories.json',encoding='utf-8'));[print(x['priority'],x['category'],x['name'],x['url'],x['pricing'],x['listing'],sep=' | ') for x in sorted(d['directories'],key=lambda x:x['priority']) if x['country'] in ('US','INTL')]"
```

3. Remove niche directories that do not match the business.
4. Deliver a table in order: directory, URL, cost, how to get listed, note. Suggest priority 1 first. Do not recommend paying for a listing without saying what it offers.

## Business profile review

Go field by field through `business-profile-fields.json`: what the user has, the limit, what is forbidden, what to change. Start with name, categories, address or service area and eligibility, which are tied to suspension. If the user quotes a limit listed in `excluded[]`, explain that it has no official source.

## Reviews

For "can I do this" questions, find the platform and the topic, answer yes, no or under which condition, and quote the source URL. For a review the user considers unfair, use `report`: what the platform accepts as grounds and where to contest. A negative opinion is not grounds for removal by itself.
