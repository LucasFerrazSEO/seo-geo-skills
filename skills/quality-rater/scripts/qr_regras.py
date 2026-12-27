# -*- coding: utf-8 -*-
"""qr_regras.py: the rules that turn facts + rubric answers into a rating.

Ordinal scale of the QRG (there are no points): one Lowest trigger is enough. Each
rule cites its source section. What is a choice of this skill, and not text of the
QRG, is marked "own model" and appears that way in the report.
"""
import hashlib
import re
from urllib.parse import urlparse

import qr_rubric as R

PQ = ["Lowest", "Lowest+", "Low", "Low+", "Medium", "Medium+", "High", "High+", "Highest"]
NM = ["Fails to Meet", "Slightly Meets", "Moderately Meets", "Highly Meets", "Fully Meets"]
REPUTACAO = ["very-negative", "negative", "mixed", "no-information", "positive", "very-positive"]
# former Portuguese level names, still accepted by the reputation command
REP_ALIAS = dict(zip("muito-negativa negativa mista sem-informacao positiva muito-positiva".split(), REPUTACAO))
AVISO = ("Rating of adherence to the Search Quality Rater Guidelines (version of 11 September 2025). Google states that "
         "rater scores are not a direct ranking signal; this report does not predict rankings.")


# ------------------------------------------------------ similarity between pages
def esboco(texto, k=128):
    p = re.findall(r"[a-zà-ÿ0-9]+", texto.lower())
    hs = {int(hashlib.md5(" ".join(p[i:i + 5]).encode("utf-8")).hexdigest()[:12], 16) for i in range(max(len(p) - 4, 0))}
    return sorted(hs)[:k]


def quase_iguais(esbocos, corte=0.6, k=128):
    """id -> {'with': id of the most similar page, 'j': estimated Jaccard} when j >= corte."""
    out, ids = {}, [i for i, s in esbocos.items() if s and len(s) >= 40]
    conj = {i: set(esbocos[i]) for i in ids}
    for n, a in enumerate(ids):
        for b in ids[n + 1:]:
            uni = sorted(conj[a] | conj[b])[:k]
            j = sum(1 for h in uni if h in conj[a] and h in conj[b]) / len(uni)
            if j >= corte:
                for x, y in ((a, b), (b, a)):
                    if j > out.get(x, {}).get("j", 0):
                        out[x] = {"with": y, "j": round(j, 2)}
    return out


# ------------------------------------------------------------ code check
def pre_nota(f, dup=None):
    al, risco = [], 0

    def soma(n, txt):
        nonlocal risco
        risco += n
        al.append(txt)

    m, r = f["markers"], f["site_info"]
    if f["status"] >= 400 or m["error"] or m["bot"] or f["js_dependent"]:
        return {"risk": 9, "label": "unreadable", "alerts": ["page not readable by a simple request (error, block or JavaScript-only content)"]}
    if f["language_ok"] is False and f["language"]["lang"] != "en":
        soma(3, "MC language outside the locale (15.4)")
    if f["mc_words"] < 150:
        soma(2, "MC with fewer than 150 words (4.6.1, 9.2)")
    elif f["mc_words"] < 300:
        soma(1, "short MC")
    if f["mc_ratio"] < 0.35:
        soma(1, "MC is the smaller part of the page text (2.4)")
    if not (r["about"] or r["contact"]):
        soma(2, "no About or Contact link (2.5.3)")
    if not (r["email"] or r["phone"] or r["whatsapp"]):
        soma(1, "no e-mail or phone number (2.5.3)")
    tema = max(f["ymyl_per_thousand"].values() or [0])
    if tema >= 8 and not f["author"]:
        soma(2, "sensitive topic vocabulary and no author identified (2.5.2, 5.5)")
    if m["ai"]:
        soma(3, "leftover of unreviewed AI text (4.6.7)")
    if m["clickbait_title"]:
        soma(2, "clickbait pattern in the title (5.2)")
    if m["paywall"]:
        soma(1, "paywall or login marker")
    if f["forms"]["sensitive"] and not f["https"]:
        soma(3, "asks for sensitive data without HTTPS (4.5.5)")
    if len(f["ads"]["networks"]) >= 3 or f["ads"]["slots"] >= 6:
        soma(1, "many ads: check the rendered page (5.3)")
    if (f["links"]["affiliate"] or f["links"]["sponsored"]) and not f["ads"]["disclosure"]:
        soma(2, "affiliate or sponsored link without visible disclosure (4.5.3)")
    if f["title_coverage"] is not None and f["title_coverage"] < 0.5:
        soma(1, "title poorly covered by the text (2.4.1)")
    if f["repeated_sentences"] > 0.15:
        soma(1, "repeated sentences within the page")
    if f["intro_words"] > 400:
        soma(1, "more than 400 words before the first subheading: possible filler (5.2.2)")
    if (f["dates"]["age_days"] or 0) > 730:
        soma(1, "no update date for more than 2 years")
    if dup:
        soma(3 if dup["j"] >= 0.8 else 2, "text %d%% identical to page %s (4.6.5)" % (round(100 * dup["j"]), dup["with"]))
    rot = "no alerts" if risco == 0 else "low risk" if risco <= 2 else "medium risk" if risco <= 4 else "high risk"
    return {"risk": risco, "label": rot, "alerts": al}


# ------------------------------------------------------------------------ rating
def notar(f, resp, rep=None, dup=None, afirm=None, query=None):
    r = {k: v[0] for k, v in resp["r"].items()}
    firme = {k: v[1] for k, v in resp["r"].items()}
    fl, af = resp.get("fl", {}), resp.get("cl", [])
    pre = pre_nota(f, dup)
    ym, tp = r["ym"], r["tp"]
    nivel_rep = (rep or {}).get("level")
    lowest, low, susp, forcas, conf, regras = [], [], [], [], [], []
    saida = {"url": f["url"], "code_check": pre, "ymyl": ["not YMYL", "may be YMYL", "clear YMYL"][ym],
             "type": R.TIPOS[tp], "reputation": nivel_rep or "not researched", "notice": AVISO}

    # 0. no rating (15.x; tool limit for a page that cannot be read)
    sem = None
    if pre["label"] == "unreadable" or tp == "err" and f["mc_words"] < 80:
        sem = "page not readable: no rating (run again with the DOM exported from the browser, --html)"
    elif f["language_ok"] is False and f["language"]["lang"] != "en":
        sem = "MC in a language outside the locale %s: Foreign Language flag, no PQ rating (15.4)" % f["locale"]
    elif fl.get("por"):
        sem = "Porn flag: no PQ rating (10.1, 15.1)"
    elif f["markers"]["paywall"] and f["mc_words"] < 200:
        sem = "MC behind a subscription or login: no PQ rating (10.1)"

    # 1. Lowest triggers (4.0 to 4.6)
    if r["pr"] == 0:
        lowest.append("harmful purpose (4.0)")
    if r["pr"] == 2 and firme["pr"]:
        lowest.append("page made for its owner, with almost no attempt to help the visitor (4.0)")
    for c, ok in fl.items():
        rot, efeito, sec = R.FLAGS[c]
        if efeito == "lowest":
            (lowest if ok else susp).append("%s (%s)" % (rot, sec))
        elif efeito == "low":
            (low if ok else susp).append("%s (%s)" % (rot, sec))
    if r["tr"] == 0 and firme["tr"]:
        lowest.append("trust at the lowest level (4.5.2)")
    if r["ef"] == 0 and r["or"] == 0:
        lowest.append("MC with little to no effort, originality or added value (4.6.6)")
    if r["wi"] == 0 and (ym >= 1 or tp == "shop"):
        lowest.append("no information about who is responsible for the website on a page that requires trust (4.5.1)")
    if r["ad"] == 0:
        lowest.append("MC blocked by ads or Supplementary Content (4.5.4)")
    if r["ti"] == 0:
        lowest.append("very misleading title (4.5.3)")
    if ym == 2 and r["es"] == 0 and r["xp"] == 0:
        lowest.append("page on a clear YMYL topic with no expertise or experience (4.5.2)")
    if nivel_rep == "very-negative":
        lowest.append("very negative reputation (4.5.2)")
    if f["forms"]["sensitive"] and not f["https"]:
        susp.append("asks for sensitive data without HTTPS (4.5.5)")
    if f["markers"]["ai"]:
        susp.append("leftover of unreviewed AI in the text (4.6.7)")
    if dup and dup["j"] >= 0.8:
        susp.append("text %d%% identical to page %s of the same site (4.6.5)" % (round(100 * dup["j"]), dup["with"]))

    # 2. Low attributes (5.0 to 5.6)
    mc = sorted([r["ef"], r["or"], r["sk"]])[1]
    if mc <= 1:
        low.append("low quality MC: low effort, originality or skill (5.2)")
    if r["mp"] <= 1:
        low.append("the page does not achieve its purpose well (5.0)")
    informativa = tp in ("art", "news", "ref") or ym >= 1
    falsas = sum(1 for x in af if x == 2)
    duvidas = sum(1 for x in af if x == 1)
    if informativa and (r["ac"] == 0 or falsas >= 3):
        lowest.append("multiple or significant inaccuracies on an informational page (4.5)")
    elif informativa and (r["ac"] == 1 or falsas):
        low.append("mild inaccuracy on an informational page (5.2)")
    elif falsas:
        susp.append("%d claim(s) probably false or outdated" % falsas)
    if duvidas >= 3:
        susp.append("%d claims that cannot be checked and may misinform (5.6)" % duvidas)
    sem_eeat = r["tr"] == 1 or max(r["xp"], r["es"]) <= 1
    if sem_eeat:
        low.append("inadequate E-E-A-T for the topic or purpose (5.1)")
    if r["ti"] == 1:
        low.append("exaggerated or slightly misleading title (5.2)")
    if r["ad"] == 1:
        low.append("ads or Supplementary Content distract from the MC (5.3)")
    if r["wi"] == 1:
        (low if (ym >= 1 or tp in ("shop", "news")) else susp).append(
            "unsatisfying information about the website or the content creator for the purpose of the page (5.5)")
    if r["cr"] == 0 and ym >= 1 and tp in ("art", "news", "ref"):
        low.append("content on a sensitive topic without an identifiable creator (5.5)")
    if nivel_rep == "negative":
        low.append("mildly negative reputation (5.4)")

    # 3. High and Highest criteria (7.0, 8.0)
    alto_mc = mc >= 3 and r["mp"] >= 3
    alto_eeat = r["tr"] >= 3 and max(r["xp"], r["es"], r["au"]) >= 3
    alto_rep = nivel_rep in ("positive", "very-positive")
    if alto_mc:
        forcas.append("MC with high effort, originality and skill that achieves its purpose well (7.1)")
    if alto_eeat:
        forcas.append("high E-E-A-T for the topic (7.3)")
    if alto_rep:
        forcas.append("%s reputation in independent sources (7.2)" % nivel_rep.replace("-", " "))
    base_ok = r["pr"] == 3 and r["ti"] == 2 and r["ad"] == 2 and r["wi"] >= 2
    if ym == 2:  # clear YMYL: very high standard (2.3, 3.4.1)
        base_ok = base_ok and r["tr"] >= 3 and r["ac"] >= 3
    n_alto = sum([alto_mc, alto_eeat, alto_rep])
    muito = [mc == 4 and r["mp"] == 4, r["tr"] == 4 and max(r["xp"], r["es"], r["au"]) == 4, nivel_rep == "very-positive"]

    # 4. decision, in order of precedence
    if lowest:
        i = 0
        regras.append("Lowest trigger: one is enough (4.0)")
    elif low:
        i = 2
        if len(low) == 1 and n_alto and not sem_eeat:
            i = 4
            regras.append("mixed page: one mild Low signal beside a High criterion stays at Medium (6.1); review by hand")
        elif sem_eeat:
            regras.append("inadequate E-E-A-T gives Low and nothing compensates for it (5.1)")
        else:
            regras.append("one Low attribute is enough for Low (5.0)")
    elif base_ok and n_alto:
        i = 6 if n_alto == 1 else 7
        regras.append("High criteria met: %d of 3 (7.0)" % n_alto)
        if any(muito) and n_alto >= 2 and not susp:
            i = 8
            regras.append("one criterion at a very high level and the others high: Highest (8.0)")
    else:
        i = 5 if n_alto else 4
        regras.append("no firm problem and High criteria not complete: Medium range (6.0)")

    # 5. caps for unconfirmed readings (own model)
    if not lowest:
        if len(susp) >= 2 and i > 5:
            i = 5
            regras.append("two or more unconfirmed suspicions hold the rating at Medium+ (own model)")
        elif len(susp) == 1 and i > 6:
            i = 6
            regras.append("one unconfirmed suspicion holds the rating at High (own model)")
        if tp == "ref" and i >= 6 and not f["links"]["external"]:
            i = 5
            regras.append("a reference page without any external source does not reach High (9.1)")
        if f["mc_words"] < 80 and tp in ("art", "news", "ref") and i > 4:
            i = 4
            regras.append("MC too short for an informational page: check whether it achieves its purpose (4.6.1)")
    for k in ("tr", "ym", "ef", "or", "sk", "mp", "ac"):
        if not firme.get(k, True):
            conf.append("uncertain reading of %s" % R.ESCALAS[k][0])
    if not nivel_rep:
        conf.append("reputation not researched: it is a mandatory step (3.3); the rating is provisional and may rise or fall")
    conf.append("layout, ads and interstitials were read from the HTML; see the rendered page without an ad blocker (0.4)")

    saida.update(pq="no rating" if sem else PQ[i], pq_index=None if sem else i, no_rating_reason=sem,
                 reasons=([sem] if sem else []) + lowest + low, suspicions=susp, strengths=forcas, confirm=conf,
                 rules=regras, answers=resp, claims=[{"t": t, "v": v} for t, v in zip(afirm or [], af)])

    # 6. Needs Met (part 3), only with a query
    if query and "nm" in r:
        n, mot = r["nm"], []
        if sem and "Foreign" in sem:
            n = 0
            mot.append("page with the Foreign Language flag: Fails to Meet in most cases (15.4.2)")
        if not sem and i <= 1 and r["in"] != "w" and n > 0:
            n = 0
            mot.append("PQ so low that the page is useless for the query (14.0)")
        if n == 4 and r["in"] not in ("w", "ks"):
            n = 3
            mot.append("Fully Meets only fits clear navigation or a verified simple fact (13.2)")
        if n >= 3 and (r["tr"] <= 1 or r["ac"] <= 1 or fl.get("aba")):
            n = 2
            mot.append("an untrustworthy, inaccurate or outdated page does not reach Highly Meets (14.0)")
        if n >= 3 and ym >= 1 and falsas:
            n = 2
            mot.append("unconfirmed accuracy on a sensitive topic (13.3)")
        if r["ti"] == 0 and n > 1:
            n = 1
            mot.append("very misleading title: capped at Slightly Meets (13.5)")
        if r.get("fr") == 1 and r.get("cu") == 0 and n > 1:
            n = 1
            mot.append("the query asks for recent content and the page is not current (18.0)")
        if f["language"]["lang"] == "en" and not f["locale"].lower().startswith("en") and n > 1:
            mot.append("page in English for the locale %s: confirm that the user expects English (23.0)" % f["locale"])
        saida.update(nm=NM[n], nm_index=n, nm_reasons=mot, intent=R.INTENCOES[r["in"]], query=query)
    return saida


# -------------------------------------------------------------------- reports
def buscas_reputacao(f):
    d = f["domain"]
    # the searches stay in Portuguese: they target reviews and complaints in the default locale (pt-BR)
    marca = f["schema"]["org"] or d.split(".")[0]
    b = ['"%s" -site:%s' % (marca, d), '"%s" avaliações -site:%s' % (marca, d), '"%s" reclamações -site:%s' % (marca, d),
         '"%s" -site:%s' % (d, d), '"%s" site:reclameaqui.com.br' % marca]
    if f["author"]:
        b.append('"%s" -site:%s' % (f["author"], d))
    return b


def relatorio_md(f, n):
    L = ["# Quality Rater: %s" % f["url"], "", "Collected: %s | locale %s | %s | %s" % (f.get("collected"), f["locale"], n["type"], n["ymyl"]), "",
         "**Page Quality: %s**%s" % (n["pq"], ("  |  **Needs Met: %s** for \"%s\" (%s)" % (n["nm"], n["query"], n["intent"])) if n.get("nm") else ""),
         "", "Reputation: %s" % n["reputation"], ""]

    def bloco(titulo, itens):
        if itens:
            L.append("## " + titulo)
            L.extend("- " + x for x in itens)
            L.append("")

    bloco("Why this rating", n["reasons"] + n["rules"])
    bloco("Needs Met: adjustments by the rules", n.get("nm_reasons"))
    bloco("Strengths", n["strengths"])
    bloco("Unconfirmed suspicions (they hold the rating down)", n["suspicions"])
    bloco("Code alerts", n["code_check"]["alerts"])
    bloco("Confirm by hand", n["confirm"])
    L += ["## Rubric answers", "", "| Criterion | Level | Firm | QRG section |", "|---|---|---|---|"]
    for k, (v, ok) in n["answers"]["r"].items():
        if k in R.ESCALAS:
            L.append("| %s | %s of %d | %s | %s |" % (R.ESCALAS[k][0], v, R.ESCALAS[k][1], "yes" if ok else "no", R.ESCALAS[k][2]))
    for c, ok in n["answers"]["fl"].items():
        L.append("| flag: %s | marked | %s | %s |" % (R.FLAGS[c][0], "yes" if ok else "no", R.FLAGS[c][2]))
    if n["answers"].get("note"):
        L += ["", "Judgement notes: " + n["answers"]["note"]]
    if n["claims"]:
        L += ["", "## Claims checked one by one", "", "| Claim | Reading |", "|---|---|"]
        rot = ["supported or plausible", "cannot be checked, may misinform", "probably false or outdated"]
        L += ["| %s | %s |" % (a["t"].replace("|", "/"), rot[a["v"]]) for a in sorted(n["claims"], key=lambda a: -a["v"])]
    r, d = f["site_info"], f["dates"]
    L += ["", "## Facts measured by code", "", "| Signal | Value |", "|---|---|",
          "| Status, HTTPS, cache | %s, %s, %s age %s |" % (f["status"], "yes" if f["https"] else "no", f["cache"]["cf"], f["cache"]["age"]),
          "| MC words and share of the text | %d, %d%% |" % (f["mc_words"], round(100 * f["mc_ratio"])),
          "| MC language | %s |" % f["language"]["lang"],
          "| About, Contact, Privacy, Terms, Editorial | %s |" % ", ".join("yes" if r[k] else "no" for k in ("about", "contact", "privacy", "terms", "editorial")),
          "| E-mail, phone, WhatsApp, CNPJ (Brazilian company number), address | %s |" % ", ".join("yes" if r[k] else "no" for k in ("email", "phone", "whatsapp", "cnpj", "address_schema")),
          "| Author | %s%s |" % (f["author"] or "not found", " (with author page)" if f["author_link"] else ""),
          "| Published, modified | %s, %s |" % (d["published"] or "n/d", d["modified"] or "n/d"),
          "| External links, domains, strong sources | %d, %d, %d |" % (f["links"]["external"], f["links"]["external_domains"], f["links"]["strong_sources"]),
          "| Ad networks, slots, affiliate links | %d, %d, %d |" % (len(f["ads"]["networks"]), f["ads"]["slots"], f["links"]["affiliate"]),
          "", "## Reputation research (3.3.3): searches to run", ""]
    L += ["- `%s`" % b for b in buscas_reputacao(f)]
    L += ["", n["notice"], ""]
    return "\n".join(L)


def relatorio_site(linhas, rep, idx):
    julg = [(i, f, n) for i, f, n in linhas if n]
    dist = {}
    for _, _, n in julg:
        dist[n["pq"]] = dist.get(n["pq"], 0) + 1
    ordem = [p for p in PQ + ["no rating"] if p in dist]
    dom = urlparse(linhas[0][1]["url"]).netloc if linhas else ""
    L = ["# Quality Rater: site %s" % dom, "",
         "Pages collected: %d | judged by the rubric: %d | reputation: %s" % (len(linhas), len(julg), (rep or {}).get("level", "not researched")), "",
         "## Page Quality distribution (judged pages)", "", "| Rating | Pages |", "|---|---|"]
    L += ["| %s | %d |" % (p, dist[p]) for p in ordem]
    L += ["", "## Judged pages, from worst to best", "", "| id | PQ | URL | Main reason |", "|---|---|---|---|"]
    for i, f, n in sorted(julg, key=lambda x: (x[2]["pq_index"] is None, x[2]["pq_index"] or 0)):
        mot = (n["reasons"] or n["suspicions"] or n["rules"] or [""])[0]
        L.append("| %d | %s | %s | %s |" % (i, n["pq"], f["url"], mot))
    cont = {}
    for _, f, _ in linhas:
        for a in pre_nota(f)["alerts"]:
            a = re.sub(r"\d+% identical to page \d+", "nearly identical to another page", a)
            cont[a] = cont.get(a, 0) + 1
    L += ["", "## Code alerts across the site", "", "| Alert | Pages |", "|---|---|"]
    L += ["| %s | %d |" % (a, c) for a, c in sorted(cont.items(), key=lambda x: -x[1])]
    L += ["", AVISO, ""]
    resumo = "%d page(s) | %d judged | %s" % (len(linhas), len(julg), ", ".join("%s %d" % (p, dist[p]) for p in ordem) or "no rating yet")
    return "\n".join(L), resumo
