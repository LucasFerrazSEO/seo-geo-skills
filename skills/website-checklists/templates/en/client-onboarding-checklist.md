# SEO and GEO client onboarding checklist

What needs to be in place in the first weeks of a project: access, Google Search Console, GA4, Google Business Profile, entity data and the measurement baseline. Without a baseline, no later report has anything to compare against.

## How to use

- Priority 1: first week. Priority 2: first month. Priority 3: when there is time.
- Owner says who does it: client, agency or both.
- Access is always a user invitation on the client's own account. Passwords are never sent by email or chat.
- An item that does not apply is marked "not applicable", with the reason.

## Access

- [ ] **Access to the domain registrar** (P1, client). Registro.br for .br domains. Confirms who owns the domain and when it expires.
- [ ] **DNS access** (P1, client). Cloudflare or the DNS provider. Needed to verify properties and set up redirects.
- [ ] **Hosting or platform access** (P1, client). Includes backups, server logs and cache settings.
- [ ] **Own CMS user** (P1, client). With the minimum role the work requires. Never someone else's user.
- [ ] **Google Search Console user** (P1, client). On the domain property, when there is one.
- [ ] **GA4 user** (P1, client). Editor role to set up events; analyst is enough to read only.
- [ ] **Google Tag Manager access** (P2, client). When tags run through GTM.
- [ ] **Manager on the Google Business Profile** (P1, client). For businesses with an address or a service area.
- [ ] **Bing Webmaster Tools** (P2, agency). Can import the site from Search Console. Bing's index feeds Copilot.
- [ ] **Bing Places and Apple Business Connect** (P3, both). For local businesses. See [diretorios-seo-local](https://github.com/LucasFerrazSEO/diretorios-seo-local).
- [ ] **Heatmaps and session recording** (P3, agency). Only after consent, where the law requires it.
- [ ] **Where leads arrive** (P2, client). CRM, email or WhatsApp. Used to match conversions with source and quality.
- [ ] **Passwords in a password manager** (P1, both). When an account cannot invite users, the password goes through a shared password manager, with two-factor authentication.

## Google Search Console

- [ ] **Domain property verified by DNS** (P1, agency). Covers http, https, www and subdomains in a single property.
- [ ] **Sitemap submitted and read without errors** (P1, agency). Only canonical URLs, with status 200 and a real lastmod.
- [ ] **Indexing report reviewed** (P1, agency). Indexed and non-indexed pages, with the reason for each group.
- [ ] **Manual actions and security issues** (P1, agency). Check there is nothing pending. If there is, it comes before any other work.
- [ ] **Queries and pages export** (P1, agency). Search Console keeps 16 months. Save the export as part of the baseline.

## GA4

- [ ] **Tag on every page, with no duplicates** (P1, agency). Two tags on the same page double the sessions.
- [ ] **Consent set up** (P1, both). Measurement only after consent, where the law requires it. Check with the client's legal team.
- [ ] **Conversions as key events** (P1, agency). Form submitted successfully (not just clicked), WhatsApp click, click to call.
- [ ] **Test conversion checked in Realtime** (P1, agency). One test submission per conversion type, then left out of the analysis.
- [ ] **Data retention set to 14 months** (P1, agency). The GA4 default is 2 months, which limits explorations.
- [ ] **Channel group for AI assistants** (P2, agency). Separates ChatGPT, Perplexity, Gemini, Claude and others from the generic Referral channel. See [ai-referrer-report](https://github.com/LucasFerrazSEO/ai-referrer-report).
- [ ] **Internal and development traffic excluded** (P2, agency). Team, agency and test environments.
- [ ] **Measurement change log** (P2, agency). Date of every change to tags, consent or events. Compare only with 28 days of data after the last change.

## Google Business Profile

- [ ] **Client as primary owner** (P1, client). The profile belongs to the business, not to whoever provides the service.
- [ ] **Primary and secondary categories** (P1, agency). The primary category weighs more than any text on the profile.
- [ ] **Consistent name, address and phone** (P1, agency). The same on the website, the profile, the official record and directories. See [diretorios-seo-local](https://github.com/LucasFerrazSEO/diretorios-seo-local).
- [ ] **Services, hours, area and real photos** (P2, both). Stock photos do not count as proof.
- [ ] **Review process** (P2, client). Ask every client served and answer every review, without offering anything in return.
- [ ] **Duplicate or old profiles** (P2, agency). Old address, old name, a profile created by someone else.

## Entity data

- [ ] **Official brand name** (P1, client). One spelling only, used on the website, schema, profiles and directories.
- [ ] **Verifiable company facts** (P1, client). Legal name, registration, founding date, address, phone, email, each with a document or public source.
- [ ] **People in charge** (P2, client). Founders and technical leads, with bio, professional license when there is one and a public profile.
- [ ] **Logo and official images** (P2, client). High resolution, at a stable URL on the company's own website.
- [ ] **Official profiles for sameAs** (P1, agency). Only profiles that exist, load and belong to the brand. See [entity-sameas-check](https://github.com/LucasFerrazSEO/entity-sameas-check).
- [ ] **Organization or LocalBusiness in JSON-LD** (P2, agency). With a stable @id and the same facts as the list above. See [schema-org-templates-br](https://github.com/LucasFerrazSEO/schema-org-templates-br).
- [ ] **How AI describes the brand today** (P1, agency). Ask each surface who the company is and note errors in name, city, service and dates.

## Baseline

- [ ] **Rankings for priority searches** (P1, agency). With date, tool and query location.
- [ ] **Initial AI citation round** (P1, agency). Fixed prompts on the AI surfaces, with date and raw text saved. See [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol).
- [ ] **Organic traffic and conversions** (P1, agency). For the last 3 to 12 months, depending on available data.
- [ ] **Initial technical audit** (P1, agency). Indexing, speed, mobile, schema, robots.txt and redirects. See [website-seo-geo-checklists](https://github.com/LucasFerrazSEO/website-seo-geo-checklists).
- [ ] **Missing measures stay as n/a** (P1, agency). Never estimate a number to fill in the baseline.

## Working agreements

- [ ] **Approval flow** (P1, both). For copy and for technical changes, with a deadline.
- [ ] **Contact channel and frequency** (P2, both). One official channel, so decisions do not get lost in side conversations.
- [ ] **Monthly report date and recipients** (P2, both). Use the monthly report template in this repository.
- [ ] **Project exit** (P2, both). How access is removed and data is handed back at the end of the contract.

---

Template from the [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates) repository by [Lucas Ferraz](https://lucasferraz.com), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may adapt it and use it with your clients, keeping the credit.
