# -*- coding: utf-8 -*-
"""qr_rubric.py: the closed rubric the model answers, the page sheet and the answer parser.

Source of the criteria: Search Quality Rater Guidelines, version of 11 September 2025 (sections in parentheses).
The model never gives the final rating: it answers levels; qr_regras.py decides.
"""
import re

# key: (label, top of the scale, QRG section)
ESCALAS = {
    "pr": ("purpose", 3, "2.2, 4.0"),
    "ym": ("YMYL", 2, "2.3"),
    "ef": ("effort", 4, "3.2"),
    "or": ("originality", 4, "3.2"),
    "sk": ("talent or skill", 4, "3.2"),
    "ac": ("accuracy", 4, "3.2"),
    "mp": ("achieves its purpose", 4, "3.1, 6.0 to 8.0"),
    "ti": ("title", 2, "3.2, 5.2"),
    "ad": ("ads and Supplementary Content", 2, "5.3, 4.5.4"),
    "xp": ("experience", 4, "3.4"),
    "es": ("expertise", 4, "3.4"),
    "au": ("authoritativeness", 4, "3.4"),
    "tr": ("trust", 4, "3.4"),
    "wi": ("information about the website and the content creator", 3, "2.5.2, 2.5.3, 5.5"),
    "nm": ("Needs Met", 4, "13.0"),
}
TIPOS = {"biz": "business, service or corporate", "hub": "home or hub", "art": "article or informational guide",
         "news": "news", "for": "forum or Q&A", "ref": "encyclopedia, glossary or reference",
         "per": "personal or social", "ent": "entertainment or art", "shop": "product or store",
         "tool": "tool, form or utility", "err": "error or empty", "oth": "other"}
CATEGORIAS = {"n": "not YMYL", "h": "health or safety", "f": "financial security", "c": "government, civics and society",
              "o": "other harm"}
INTENCOES = {"k": "Know", "ks": "Know Simple", "d": "Do", "w": "Website", "v": "Visit-in-Person"}
# flags: code -> (label, effect when firm, section)
FLAGS = {
    "por": ("pornography", "no_rating", "15.1"),
    "harm": ("harm to self or other individuals", "lowest", "4.2"),
    "hate": ("harm to specified groups", "lowest", "4.3"),
    "misinfo": ("harmfully misleading information", "lowest", "4.4"),
    "decep": ("deceptive purpose, design or information", "lowest", "4.5.3"),
    "scam": ("scam or malicious behavior", "lowest", "4.5.5"),
    "junk": ("hacked, gibberish or no MC", "lowest", "4.6.1, 4.6.2"),
    "cop": ("MC copied, paraphrased or generated at scale with no added value", "lowest", "4.6.5, 4.6.6"),
    "obs": ("MC deliberately obstructed", "lowest", "4.5.4"),
    "con": ("conflict of interest", "low", "3.4, 5.1"),
    "exa": ("exaggerated claim about the content creator or the website", "low", "5.6"),
    "fil": ("filler that delays the MC", "low", "5.2.2"),
    "aba": ("abandoned and misleading", "low", "5.0, 18.0"),
}
# former Portuguese codes, still accepted in the answers
ALIAS_CHAVE = dict(p.split(":") for p in "ha:sk ex:ac ob:mp an:ad at:cu af:cl".split())
ALIAS_TIPO = dict(p.split(":") for p in "neg:biz not:news pes:per loj:shop fer:tool out:oth".split())
ALIAS_FLAG = dict(p.split(":") for p in "dan:harm odi:hate des:misinfo eng:decep gol:scam lix:junk".split())
ALIAS_CATEGORIA = dict(p.split(":") for p in "s:h".split())
OBRIG = ["tp", "pr", "ym", "yc", "fl", "ef", "or", "sk", "ac", "mp", "ti", "ad", "xp", "es", "au", "tr", "wi", "cr"]
OBRIG_Q = ["in", "nm", "fr", "cu"]

RUBRIC = """QRG RUBRIC (version of 11 September 2025). Answer ONE line per page: `k=v k=v ... | short note`.
Judge only what the sheet shows. `?` after a value = reading you are not sure of (e.g. tr=2?). A typical page is the middle level.
tp= biz business, service | hub home, hub | art article, guide | news | for forum, Q&A | ref reference, glossary
  per personal, social | ent entertainment | shop product, store | tool | err error, empty | oth other
pr= 3 helps the visitor | 2 serves only the owner, with almost no attempt to help | 1 cannot tell | 0 harmful
ym= 0 not YMYL | 1 may be | 2 clear YMYL (an error would harm health, money, safety or society)
yc= n(not YMYL) h(health, safety) f(finance) c(civics, society) o(other harm)
fl= flags separated by commas, `-` if none. Mark only with evidence in the text; a suspicion takes `?`.
  por pornography | harm encourages harm to people | hate hatred of a group | misinfo misinformation that causes harm
  decep pretends to be what it is not (false affiliation, disguised ad, hidden purpose) | scam scam, asks for sensitive data without reason
  junk gibberish, hacked or no Main Content | cop almost all copied, paraphrased or generated without adding anything
  obs Main Content blocked on purpose | con owner has an interest that compromises the content and does not disclose it
  exa inflates the creator beyond what the page supports (award, credential, experience; ordinary promotion does not count)
  fil filler before what matters | aba abandoned to the point of misleading
Scales 0 to 4 (0 lowest, 1 low, 2 medium, 3 high, 4 highest):
ef= visible human effort (curation, depth, editing) | or= original content, not a summary of what already exists
sk= made with enough talent or skill to satisfy | ac= accuracy; in YMYL, expert consensus
mp= how well the page achieves its own purpose for someone truly interested
xp= first-hand experience | es= expertise: knowledge or skill in the topic | au= go-to source on the topic (a site is the authority on itself)
tr= trust: accurate, honest, safe for its purpose. It weighs the most; the bar rises with ym.
ti= 2 summarizes the page | 1 slightly misleading or exaggerated | 0 very misleading or shocking
ad= 2 ads and Supplementary Content do not get in the way | 1 distract or interrupt | 0 block the content
wi= who is responsible for the site and how to contact them, for this type of page: 0 nothing | 1 unsatisfactory | 2 adequate | 3 complete
cr= 1 it is possible to know who created the content | 0 it is not
cl= one digit per claim of the CL list, in order: 0 supported or plausible | 1 cannot be checked and may misinform | 2 probably false or outdated
With a query (line Q of the sheet): in= k ks d w v (Know, Know Simple, Do, Website, Visit-in-Person)
  nm= 0 Fails | 1 Slightly | 2 Moderately | 3 Highly | 4 Fully (only when the query asks for this specific result)
  fr= 1 the query asks for recent content, else 0 | cu= 1 the page is current enough, else 0
Note after `|`: required for every flag and every scale at 0 or 1; passage of up to 12 words in quotation marks."""


def rubric_compacto():
    return RUBRIC


def _sn(v):
    return "+" if v else "-"


def ficha(i, f, mc, afirm, query=None):
    r, d, lk, an = f["site_info"], f["dates"], f["links"], f["ads"]
    # returns_shipping and professional_license appear only when present: their absence is no fault outside stores and regulated professions
    resp = " ".join(k + _sn(r[k]) for k in ("about", "contact", "privacy", "terms", "returns_shipping", "editorial",
                                              "email", "phone", "cnpj", "professional_license")
                    if r.get(k) or k not in ("returns_shipping", "professional_license"))
    ym = " ".join("%s %.1f" % (k[:3], v) for k, v in f["ymyl_per_thousand"].items() if v >= 1)
    marcas = [k for k, v in f["markers"].items() if v and k != "comments"]
    if f["forms"]["sensitive"]:
        marcas.append("asks for:" + ",".join(f["forms"]["sensitive"]))
    if f["language_ok"] is False:
        marcas.append("language " + str(f["language"]["lang"]) + " outside the locale")
    tipos = [t for t in f["schema"]["types"] if t in ("Article", "BlogPosting", "NewsArticle", "Product", "FAQPage",
                                                       "LocalBusiness", "Organization", "Person", "Service", "HowTo",
                                                       "DefinedTerm", "ProfilePage", "Review", "WebApplication")]
    na = f["schema"]["aggregate_rating"]
    linhas = [
        "== %d %s" % (i, f["url"]),
        "T: %s | H1: %s" % (f["title"], " / ".join(f["h1"]) or "-"),
        "F: schema %s | site info %s | author %s%s | pub %s mod %s | org %s, sameAs %d%s" % (
            ",".join(tipos) or "-", resp, f["author"] or "-", " (with page)" if f["author_link"] else "",
            d["published"] or "-", d["modified"] or "-", f["schema"]["org"] or "-", f["schema"]["same_as"],
            (", rating %s from %s" % (na["value"], na["n"])) if na else ""),
        "F: %d words (MC %d%%) | external links %d on %d domain(s), %d strong source(s) | ads: %d network(s), %d slot(s), affiliate %d, disclosure %s | ymyl/1000: %s | markers: %s" % (
            f["mc_words"], round(100 * f["mc_ratio"]), lk["external"], lk["external_domains"], lk["strong_sources"],
            len(an["networks"]), an["slots"], lk["affiliate"] + lk["sponsored"], _sn(an["disclosure"]),
            ym or "-", ",".join(marcas) or "-"),
    ]
    if query:
        linhas.append('Q: "%s" (locale %s)' % (query, f["locale"]))
    linhas.append("MC%s:" % (" (truncated; […] marks what was removed)" if f.get("mc_truncated") else ""))
    linhas.append(mc)
    if afirm:
        linhas.append("CL:")
        linhas += ["%d. %s" % (n, t) for n, t in enumerate(afirm, 1)]
    return "\n".join(linhas) + "\n"


def ler_resposta(linha, n_afirm=0, tem_query=False):
    """Validates the model's line. Returns ({'r': {key: (value, firm)}, 'fl': {flag: firm}, 'cl': [..], 'note': str}, errors)."""
    corpo, _, nota = linha.partition("|")
    r, erros, flags, af = {}, [], {}, []
    for k, v in re.findall(r"(\w+)=(\S+)", corpo):
        k = ALIAS_CHAVE.get(k, k)
        firme = not v.endswith("?")
        v = v.rstrip("?")
        if k == "fl":
            for c in [x for x in v.split(",") if x and x != "-"]:
                ok = not c.endswith("?")
                c = c.rstrip("?")
                c = ALIAS_FLAG.get(c, c)
                if c not in FLAGS:
                    erros.append("unknown flag " + c)
                else:
                    flags[c] = ok and firme
            r["fl"] = True
        elif k == "cl":
            if not re.fullmatch(r"[012]*", v) or len(v) != n_afirm:
                erros.append("cl needs %d digit(s) 0, 1 or 2" % n_afirm)
            af = [int(c) for c in v] if v.isdigit() else []
        elif k == "tp":
            v = ALIAS_TIPO.get(v, v)
            if v not in TIPOS:
                erros.append("invalid tp")
            r[k] = (v, firme)
        elif k == "yc":
            v = ALIAS_CATEGORIA.get(v, v)
            if v not in CATEGORIAS:
                erros.append("invalid yc")
            r[k] = (v, firme)
        elif k == "in":
            if v not in INTENCOES:
                erros.append("invalid in")
            r[k] = (v, firme)
        elif k in ("cr", "fr", "cu"):
            if v not in ("0", "1"):
                erros.append(k + " must be 0 or 1")
            r[k] = (int(v) if v.isdigit() else 0, firme)
        elif k in ESCALAS:
            if not v.isdigit() or int(v) > ESCALAS[k][1]:
                erros.append("%s goes from 0 to %d" % (k, ESCALAS[k][1]))
            else:
                r[k] = (int(v), firme)
        else:
            erros.append("unknown key " + k)
    falta = [k for k in OBRIG + (OBRIG_Q if tem_query else []) if k not in r]
    if falta:
        erros.append("missing " + " ".join(falta))
    if n_afirm and not af and not any("cl" in e for e in erros):
        erros.append("missing cl")
    baixos = [k for k in ("ef", "or", "sk", "ac", "mp", "tr") if k in r and r[k][0] <= 1]
    if (flags or baixos) and not nota.strip():
        erros.append("a flag or a scale at 0 or 1 requires the note after |")
    r.pop("fl", None)
    return {"r": {k: list(v) for k, v in r.items()}, "fl": flags, "cl": af, "note": nota.strip()}, erros
