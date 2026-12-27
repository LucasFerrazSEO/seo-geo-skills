# Rating rules applied by qr_regras.py

Source: Search Quality Rater Guidelines, 11 September 2025. The "Section" column points to the section of the guidelines that supports each rule. This file only states what the code does.

Page Quality scale: Lowest, Lowest+, Low, Low+, Medium, Medium+, High, High+, Highest. It is ordinal: there are no points or weights.

## Order of decision

| Order | Condition | Result | Section |
|---|---|---|---|
| 0 | unreadable page, MC behind a subscription, pornography, language outside the locale (English does not count) | no rating | 10.1, 15.x |
| 1 | harmful purpose; page made only for its owner; any firm flag harm, hate, misinfo, decep, scam, junk, cop, obs; trust 0; effort 0 and originality 0; no information about who is responsible on a YMYL page or store; MC blocked; very misleading title; clear YMYL without expertise or experience; multiple inaccuracies on an informational page; very negative reputation | Lowest (one is enough) | 4.0 to 4.6 |
| 2 | inadequate E-E-A-T (trust 1, or experience and expertise up to 1) | Low, with no compensation | 5.1 |
| 3 | low MC; does not achieve its purpose well; mild inaccuracy on an informational page; exaggerated title; ads that distract; unsatisfying information on a YMYL page, store or news page; sensitive content without a creator; firm flags con, exa, fil, aba; negative reputation | Low (one is enough) | 5.0 to 5.6 |
| 4 | a single Low attribute (other than E-E-A-T) beside a High criterion | Medium, marked "mixed page: review by hand" | 6.1 |
| 5 | preconditions (beneficial purpose, title summarizes the page, ads do not get in the way, adequate information; in clear YMYL, high trust and accuracy) and at least one criterion: high MC, high E-E-A-T, positive reputation | High (one criterion), High+ (two or three) | 7.0 |
| 6 | the same, with one criterion at a very high level, two or more criteria and no suspicion | Highest | 8.0 |
| 7 | everything else | Medium; Medium+ if there is a High criterion without the preconditions | 6.0 |

## Own model (not text of the QRG)

- A flag or alert that is not firm becomes a "suspicion": one holds the rating at High; two or more, at Medium+.
- High+ for two or three High criteria.
- A reference page without any external source does not go above Medium+ (reading of 9.1).
- The risk of the code check in the triage (sum of code alerts) only helps to choose what to judge. It is not a rating.

## Needs Met (only with a query)

The model gives the level; the code applies the caps: the Foreign Language flag gives Fails to Meet (15.4.2); PQ Lowest outside a navigation query gives Fails to Meet (14.0); Fully Meets only with Website or Know Simple intent (13.2); an untrustworthy, inaccurate or abandoned page stays below Highly Meets (14.0); a very misleading title is capped at Slightly Meets (13.5); a query that asks for recent content with an old page is capped at Slightly Meets (18.0).
