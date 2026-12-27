---
name: website-checklists
description: Run a verifiable website checklist or fill a working SEO document. Use when the user is about to launch, migrate, back up, secure or hand over a website, set up domain email, Search Console or Analytics, recover a hacked site, or review Core Web Vitals, accessibility or cookie consent, and wants to know what to check. Also use when they need a blank SEO brief, content brief, client onboarding checklist or monthly SEO and GEO report. For the legal text of Brazilian obligations, use brazil-compliance.
license: MIT
---

# Website checklists

## Checklists

`checklists/` has 20 files in Brazilian Portuguese. Each item has a code, a priority (`Obrigatório` required, `Recomendado` recommended, `Opcional` optional), the reason and the source. Translate the items for the user when they write in another language and keep the code.

| Situation | File |
|---|---|
| domain, hosting | `01-dominio.md`, `02-hospedagem.md` |
| build and launch | `03-criar-site.md`, `07-lancamento.md` |
| hacked site, emergency | `04-site-hackeado.md`, `10-manutencao-emergencial.md` |
| Cloudflare, security | `05-cloudflare.md`, `06-seguranca.md` |
| marketing, AI visibility | `08-marketing.md`, `18-geo-visibilidade-em-ia.md` |
| routine maintenance, backup | `09-manutencao-periodica.md`, `12-backup-e-restauracao.md` |
| domain email | `11-email-do-dominio.md` |
| migration, change of supplier | `13-migracao.md`, `19-troca-de-fornecedor.md` |
| Search Console and Analytics | `14-search-console-e-analytics.md` |
| performance, accessibility | `15-performance-core-web-vitals.md`, `17-acessibilidade.md` |
| privacy and cookies | `16-lgpd-e-cookies.md` |
| online store | `20-loja-virtual.md` |

### How to run one

1. Open only the file that matches the situation. If two apply, start with the one closest to the deadline.
2. Check what you can check yourself: files in the project, public pages, headers, commands. Record the evidence for each item.
3. Ask the user about what only they can see (panels, contracts, passwords in a vault). Never ask for the password itself.
4. Mark each item as done, missing, not applicable or not verified. An item without evidence is "not verified", never "done".
5. Report the missing required items first, with code, reason and next action, then the recommended ones.

Do not change anything on a live site while running a checklist. Propose the change and wait for approval. In a hacked site, preserve a copy and the logs before cleaning.

## Working documents

`templates/en/`, `templates/pt-BR/` and `templates/es/`:

| Document | English | Portuguese | Spanish |
|---|---|---|---|
| SEO brief | `seo-brief.md` | `briefing-seo.md` | `briefing-seo.md` |
| Content brief | `content-brief.md` | `briefing-de-conteudo.md` | `briefing-de-contenido.md` |
| Client onboarding | `client-onboarding-checklist.md` | `checklist-onboarding-cliente.md` | `checklist-onboarding-cliente.md` |
| Monthly report | `monthly-seo-geo-report.md` | `relatorio-mensal-seo-geo.md` | `informe-mensual-seo-geo.md` |

Copy the template to the user's folder and fill only what the user gave or what was measured, with source and date. Leave the rest blank and list what is missing. In the monthly report, a number without a source stays out, and a change between two months is described without claiming a cause.
