# -*- coding: utf-8 -*-
"""qr_html.py: HTML reports (page and site), single file, no external dependency."""
import re
from html import escape as e
from urllib.parse import urlparse

import qr_regras as G
import qr_rubric as R

CSS = """
:root{--bg:#f6f7f9;--card:#fff;--tx:#1b2330;--mut:#5d6878;--bd:#e2e6ec;--ac:#1f4fd8;
--bom:#17803d;--med:#b7791f;--ruim:#c0392b;--bomb:#e7f5ec;--medb:#fdf3df;--ruimb:#fbe9e7}
@media (prefers-color-scheme:dark){:root{--bg:#12161c;--card:#1b212b;--tx:#e8ecf2;--mut:#9aa6b6;--bd:#2c3542;
--ac:#7ea2ff;--bom:#5fd08a;--med:#e6b455;--ruim:#f08a7c;--bomb:#173324;--medb:#3a2f14;--ruimb:#3b1f1c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 56px}
h1{font-size:1.45rem;margin:0 0 4px;line-height:1.25}h2{font-size:1.08rem;margin:0 0 12px}
a{color:var(--ac);word-break:break-all}.mut{color:var(--mut);font-size:.9rem}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:18px 20px;margin:16px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
.nota{font-size:2rem;font-weight:700;line-height:1.1;margin:4px 0 10px}
.esc{display:flex;gap:3px;margin:6px 0 4px}.esc span{flex:1;height:10px;border-radius:3px;background:var(--bd)}
.esc span.on{background:var(--ac)}.esc span.at{outline:2px solid var(--tx);outline-offset:1px}
.leg{display:flex;justify-content:space-between;font-size:.75rem;color:var(--mut)}
ul{margin:0;padding-left:20px}li{margin:4px 0}
.tag{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.8rem;font-weight:600;white-space:nowrap}
.bom{color:var(--bom);background:var(--bomb)}.med{color:var(--med);background:var(--medb)}.ruim{color:var(--ruim);background:var(--ruimb)}
.faixa{border-left:4px solid var(--bd);padding-left:14px}.faixa.bom{background:none;border-color:var(--bom)}
.faixa.med{background:none;border-color:var(--med)}.faixa.ruim{background:none;border-color:var(--ruim)}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--bd);vertical-align:top}
th{font-size:.78rem;text-transform:uppercase;letter-spacing:.04em;color:var(--mut)}
.bar{display:inline-flex;gap:2px;vertical-align:middle;margin-right:8px}.bar i{width:14px;height:8px;border-radius:2px;background:var(--bd)}
.bar i.on{background:var(--ac)}code{background:var(--bg);border:1px solid var(--bd);border-radius:6px;padding:2px 6px;font-size:.85rem;word-break:break-all}
footer{color:var(--mut);font-size:.85rem;margin-top:24px}
"""


def _doc(titulo, corpo):
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta name=\"robots\" content=\"noindex\">"
            "<title>%s</title><style>%s</style></head><body><main>%s</main></body></html>" % (e(titulo), CSS, corpo))


def _escala(niveis, i):
    if i is None:
        return ""
    return ("<div class=\"esc\">%s</div><div class=\"leg\"><span>%s</span><span>%s</span></div>" % (
        "".join("<span class=\"%s\"></span>" % ("on at" if k == i else "on" if k < i else "") for k in range(len(niveis))),
        e(niveis[0]), e(niveis[-1])))


def _classe_pq(i):
    return "med" if i is None else "ruim" if i <= 3 else "med" if i <= 5 else "bom"


def _lista(titulo, itens, classe=""):
    if not itens:
        return ""
    return "<section class=\"card\"><div class=\"faixa %s\"><h2>%s</h2><ul>%s</ul></div></section>" % (
        classe, e(titulo), "".join("<li>%s</li>" % e(x) for x in itens))


def _barra(v, mx):
    return "<span class=\"bar\">%s</span>" % "".join("<i class=\"%s\"></i>" % ("on" if k < v else "") for k in range(mx))


def _sn(v):
    return "<span class=\"tag %s\">%s</span>" % (("bom", "yes") if v else ("med", "no"))


def pagina(f, n):
    i = n["pq_index"]
    topo = ("<p class=\"mut\">Assessment by the Search Quality Rater Guidelines (version of 11 September 2025)</p>"
            "<h1>%s</h1><p><a href=\"%s\">%s</a></p><p class=\"mut\">Collected on %s · locale %s · %s · %s</p>" % (
                e(f.get("title") or f["url"]), e(f["url"]), e(f["url"]), e(str(f.get("collected"))), e(f["locale"]),
                e(n["type"]), e(n["ymyl"])))
    cards = "<div class=\"card\"><div class=\"mut\">Page Quality</div><div class=\"nota\">%s</div>%s</div>" % (
        e(n["pq"]), _escala(G.PQ, i))
    if n.get("nm"):
        cards += ("<div class=\"card\"><div class=\"mut\">Needs Met for “%s”</div><div class=\"nota\">%s</div>%s"
                  "<p class=\"mut\">Intent read: %s</p></div>" % (e(n["query"]), e(n["nm"]), _escala(G.NM, n["nm_index"]), e(n["intent"])))
    cards += "<div class=\"card\"><div class=\"mut\">Reputation outside the site</div><div class=\"nota\" style=\"font-size:1.4rem\">%s</div>%s</div>" % (
        e(n["reputation"].replace("-", " ")), "<p class=\"mut\">%s</p>" % e(n.get("reputation_sources") or "") if n.get("reputation_sources") else "")
    h = [topo, "<div class=\"grid\">%s</div>" % cards,
         _lista("Why this rating", n["reasons"] + n["rules"], _classe_pq(i)),
         _lista("Needs Met: adjustments by the rules", n.get("nm_reasons"), "med"),
         _lista("Strengths", n["strengths"], "bom"),
         _lista("Unconfirmed suspicions (they hold the rating down)", n["suspicions"], "med"),
         _lista("Code alerts", n["code_check"]["alerts"], "med"),
         _lista("Confirm by hand", n["confirm"])]

    lin = []
    for k, (v, ok) in n["answers"]["r"].items():
        if k in R.ESCALAS:
            rot, mx, sec = R.ESCALAS[k]
            lin.append("<tr><td>%s</td><td>%s%d of %d</td><td>%s</td><td class=\"mut\">%s</td></tr>" % (
                e(rot), _barra(v, mx), v, mx, _sn(ok), e(sec)))
    for c, ok in n["answers"]["fl"].items():
        lin.append("<tr><td>Flag: %s</td><td><span class=\"tag ruim\">marked</span></td><td>%s</td><td class=\"mut\">%s</td></tr>" % (
            e(R.FLAGS[c][0]), _sn(ok), e(R.FLAGS[c][2])))
    h.append("<section class=\"card\"><h2>Rubric answers</h2><div class=\"tw\"><table><thead><tr><th>Criterion</th>"
             "<th>Level</th><th>Firm reading</th><th>QRG section</th></tr></thead><tbody>%s</tbody></table></div>%s</section>" % (
                 "".join(lin), ("<p class=\"mut\">Judgement notes: %s</p>" % e(n["answers"]["note"])) if n["answers"].get("note") else ""))

    if n["claims"]:
        rot = [("bom", "supported or plausible"), ("med", "cannot be checked, may misinform"), ("ruim", "probably false or outdated")]
        h.append("<section class=\"card\"><h2>Claims checked one by one</h2><div class=\"tw\"><table><thead><tr><th>Claim</th>"
                 "<th>Reading</th></tr></thead><tbody>%s</tbody></table></div></section>" % "".join(
                     "<tr><td>%s</td><td><span class=\"tag %s\">%s</span></td></tr>" % (e(a["t"]), rot[a["v"]][0], rot[a["v"]][1])
                     for a in sorted(n["claims"], key=lambda a: -a["v"])))

    r, d, lk, an = f["site_info"], f["dates"], f["links"], f["ads"]
    fatos = [("Status and HTTPS", "%s · HTTPS %s" % (f["status"], "yes" if f["https"] else "no")),
             ("Cache at collection", "%s, age %s" % (f["cache"]["cf"] or "n/d", f["cache"]["age"] or "n/d")),
             ("Main Content words", "%d (%d%% of the page text)" % (f["mc_words"], round(100 * f["mc_ratio"]))),
             ("Content language", str(f["language"]["lang"])),
             ("Author", (f["author"] or "not found") + (" (with author page)" if f["author_link"] else "")),
             ("Published and modified", "%s · %s" % (d["published"] or "n/d", d["modified"] or "n/d")),
             ("External links", "%d on %d domain(s), %d strong source(s)" % (lk["external"], lk["external_domains"], lk["strong_sources"])),
             ("Ads", "%d network(s), %d slot(s), %d affiliate or sponsored link(s)" % (len(an["networks"]), an["slots"], lk["affiliate"] + lk["sponsored"])),
             ("Organization in schema", "%s · %d sameAs" % (f["schema"]["org"] or "n/d", f["schema"]["same_as"]))]
    nomes = [("about", "About"), ("contact", "Contact"), ("privacy", "Privacy"), ("terms", "Terms"),
             ("editorial", "Editorial policy"), ("returns_shipping", "Returns and shipping"), ("email", "E-mail"), ("phone", "Phone"),
             ("whatsapp", "WhatsApp"), ("cnpj", "CNPJ (Brazilian company number)"), ("address_schema", "Address"), ("professional_license", "Professional license")]
    h.append("<section class=\"card\"><h2>Facts measured by code</h2><div class=\"tw\"><table><tbody>%s</tbody></table></div>"
             "<p style=\"margin-top:14px\">%s</p></section>" % (
                 "".join("<tr><th>%s</th><td>%s</td></tr>" % (e(a), e(b)) for a, b in fatos),
                 # returns and shipping only applies to stores and a professional license only to regulated professions:
                 # when absent they are not shown (they are not a fault on other types of site)
                 " ".join("<span class=\"tag %s\">%s: %s</span>" % ("bom" if r.get(k) else "med", e(t), "yes" if r.get(k) else "no")
                          for k, t in nomes if r.get(k) or k not in ("professional_license", "returns_shipping"))))
    h.append("<section class=\"card\"><h2>Reputation research: searches to run</h2><ul>%s</ul></section>" % "".join(
        "<li><code>%s</code></li>" % e(b) for b in G.buscas_reputacao(f)))
    h.append("<footer>%s</footer>" % e(n["notice"]))
    return _doc("Quality Rater: " + (f.get("title") or f["url"]), "".join(h))


def site(linhas, rep, idx):
    julg = [(i, f, n) for i, f, n in linhas if n]
    dist = {}
    for _, _, n in julg:
        dist[n["pq"]] = dist.get(n["pq"], 0) + 1
    dom = urlparse(linhas[0][1]["url"]).netloc if linhas else ""
    mx = max(dist.values() or [1])
    h = ["<p class=\"mut\">Assessment by the Search Quality Rater Guidelines (version of 11 September 2025)</p><h1>Site %s</h1>" % e(dom),
         "<div class=\"grid\"><div class=\"card\"><div class=\"mut\">Pages collected</div><div class=\"nota\">%d</div></div>"
         "<div class=\"card\"><div class=\"mut\">Judged by the rubric</div><div class=\"nota\">%d</div></div>"
         "<div class=\"card\"><div class=\"mut\">Reputation outside the site</div><div class=\"nota\" style=\"font-size:1.4rem\">%s</div></div></div>" % (
             len(linhas), len(julg), e((rep or {}).get("level", "not researched").replace("-", " ")))]
    if dist:
        h.append("<section class=\"card\"><h2>Page Quality distribution (judged pages)</h2><div class=\"tw\"><table><tbody>%s</tbody></table></div></section>" % "".join(
            "<tr><th style=\"width:110px\">%s</th><td><div style=\"background:var(--ac);height:14px;border-radius:4px;width:%d%%;min-width:6px;display:inline-block;vertical-align:middle\"></div> %d</td></tr>" % (
                e(p), round(100 * dist[p] / mx), dist[p]) for p in G.PQ + ["no rating"] if p in dist))
        h.append("<section class=\"card\"><h2>Judged pages, from worst to best</h2><div class=\"tw\"><table><thead><tr><th>Rating</th><th>Page</th>"
                 "<th>Main reason</th></tr></thead><tbody>%s</tbody></table></div></section>" % "".join(
                     "<tr><td><span class=\"tag %s\">%s</span></td><td><a href=\"p/%03d/report.html\">%s</a></td><td>%s</td></tr>" % (
                         _classe_pq(n["pq_index"]), e(n["pq"]), i, e(urlparse(f["url"]).path or "/"),
                         e((n["reasons"] or n["suspicions"] or n["rules"] or [""])[0]))
                     for i, f, n in sorted(julg, key=lambda x: (x[2]["pq_index"] is None, x[2]["pq_index"] or 0))))
    cont, risco = {}, []
    for i, f, _ in linhas:
        p = G.pre_nota(f)
        risco.append((p["risk"], i, f, p))
        for a in p["alerts"]:
            a = re.sub(r"\d+% identical to page \d+", "nearly identical to another page", a)
            cont[a] = cont.get(a, 0) + 1
    if cont:
        h.append("<section class=\"card\"><h2>Code alerts across the site</h2><div class=\"tw\"><table><thead><tr><th>Alert</th><th>Pages</th></tr></thead><tbody>%s</tbody></table></div></section>" % "".join(
            "<tr><td>%s</td><td>%d</td></tr>" % (e(a), c) for a, c in sorted(cont.items(), key=lambda x: -x[1])))
    h.append("<section class=\"card\"><h2>All pages, by risk measured by code</h2><div class=\"tw\"><table><thead><tr><th>Risk</th><th>Page</th>"
             "<th>Words</th><th>Alerts</th></tr></thead><tbody>%s</tbody></table></div><p class=\"mut\">The risk only helps to choose what to judge. It is not a rating.</p></section>" % "".join(
                 "<tr><td><span class=\"tag %s\">%s</span></td><td><a href=\"%s\">%s</a></td><td>%d</td><td>%s</td></tr>" % (
                     "bom" if p["risk"] == 0 else "med" if p["risk"] <= 4 else "ruim", e(p["label"]), e(f["url"]),
                     e(urlparse(f["url"]).path or "/"), f["mc_words"], e("; ".join(p["alerts"])))
                 for _, i, f, p in sorted(risco, key=lambda x: -x[0])))
    h.append("<footer>%s</footer>" % e(G.AVISO))
    return _doc("Quality Rater: site " + dom, "".join(h))
