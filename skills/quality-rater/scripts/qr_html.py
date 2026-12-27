# -*- coding: utf-8 -*-
"""qr_html.py — relatórios em HTML (página e site), arquivo único, sem dependência externa."""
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
    return ("<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\">"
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
    return "<span class=\"tag %s\">%s</span>" % (("bom", "sim") if v else ("med", "não"))


def pagina(f, n):
    i = n["pq_indice"]
    topo = ("<p class=\"mut\">Diagnóstico pelas Search Quality Rater Guidelines (versão de 11/09/2025)</p>"
            "<h1>%s</h1><p><a href=\"%s\">%s</a></p><p class=\"mut\">Coleta em %s · locale %s · %s · %s</p>" % (
                e(f.get("titulo") or f["url"]), e(f["url"]), e(f["url"]), e(str(f.get("coletado"))), e(f["locale"]),
                e(n["tipo"]), e(n["ymyl"])))
    cards = "<div class=\"card\"><div class=\"mut\">Page Quality</div><div class=\"nota\">%s</div>%s</div>" % (
        e(n["pq"]), _escala(G.PQ, i))
    if n.get("nm"):
        cards += ("<div class=\"card\"><div class=\"mut\">Needs Met para “%s”</div><div class=\"nota\">%s</div>%s"
                  "<p class=\"mut\">Intenção lida: %s</p></div>" % (e(n["query"]), e(n["nm"]), _escala(G.NM, n["nm_indice"]), e(n["intencao"])))
    cards += "<div class=\"card\"><div class=\"mut\">Reputação fora do site</div><div class=\"nota\" style=\"font-size:1.4rem\">%s</div>%s</div>" % (
        e(n["reputacao"].replace("-", " ")), "<p class=\"mut\">%s</p>" % e(n.get("reputacao_fontes") or "") if n.get("reputacao_fontes") else "")
    h = [topo, "<div class=\"grid\">%s</div>" % cards,
         _lista("Por que esta nota", n["motivos"] + n["regras"], _classe_pq(i)),
         _lista("Needs Met: ajustes pelas regras", n.get("nm_motivos"), "med"),
         _lista("Forças", n["forcas"], "bom"),
         _lista("Suspeitas não confirmadas (seguram a nota)", n["suspeitas"], "med"),
         _lista("Alertas do código", n["pre"]["alertas"], "med"),
         _lista("Confirmar à mão", n["confirmar"])]

    lin = []
    for k, (v, ok) in n["respostas"]["r"].items():
        if k in R.ESCALAS:
            rot, mx, sec = R.ESCALAS[k]
            lin.append("<tr><td>%s</td><td>%s%d de %d</td><td>%s</td><td class=\"mut\">%s</td></tr>" % (
                e(rot), _barra(v, mx), v, mx, _sn(ok), e(sec)))
    for c, ok in n["respostas"]["fl"].items():
        lin.append("<tr><td>Flag: %s</td><td><span class=\"tag ruim\">marcada</span></td><td>%s</td><td class=\"mut\">%s</td></tr>" % (
            e(R.FLAGS[c][0]), _sn(ok), e(R.FLAGS[c][2])))
    h.append("<section class=\"card\"><h2>Respostas do rubric</h2><div class=\"tw\"><table><thead><tr><th>Critério</th>"
             "<th>Nível</th><th>Leitura firme</th><th>Seção das QRG</th></tr></thead><tbody>%s</tbody></table></div>%s</section>" % (
                 "".join(lin), ("<p class=\"mut\">Notas do julgamento: %s</p>" % e(n["respostas"]["nota"])) if n["respostas"].get("nota") else ""))

    if n["afirmacoes"]:
        rot = [("bom", "sustentada ou plausível"), ("med", "sem como conferir, pode desinformar"), ("ruim", "provavelmente falsa ou vencida")]
        h.append("<section class=\"card\"><h2>Afirmações conferidas uma a uma</h2><div class=\"tw\"><table><thead><tr><th>Afirmação</th>"
                 "<th>Leitura</th></tr></thead><tbody>%s</tbody></table></div></section>" % "".join(
                     "<tr><td>%s</td><td><span class=\"tag %s\">%s</span></td></tr>" % (e(a["t"]), rot[a["v"]][0], rot[a["v"]][1])
                     for a in sorted(n["afirmacoes"], key=lambda a: -a["v"])))

    r, d, lk, an = f["resp"], f["datas"], f["links"], f["anuncios"]
    fatos = [("Status e HTTPS", "%s · HTTPS %s" % (f["status"], "sim" if f["https"] else "não")),
             ("Cache na coleta", "%s, age %s" % (f["cache"]["cf"] or "n/d", f["cache"]["age"] or "n/d")),
             ("Palavras do conteúdo principal", "%d (%d%% do texto da página)" % (f["palavras_mc"], round(100 * f["mc_ratio"]))),
             ("Idioma do conteúdo", str(f["idioma"]["lang"])),
             ("Autor", (f["autor"] or "não encontrado") + (" (com página de autor)" if f["link_autor"] else "")),
             ("Publicado e modificado", "%s · %s" % (d["publicado"] or "n/d", d["modificado"] or "n/d")),
             ("Links externos", "%d em %d domínios, %d fonte forte" % (lk["externos"], lk["dominios_ext"], lk["fontes_fortes"])),
             ("Anúncios", "%d rede, %d slot, %d link de afiliado ou patrocinado" % (len(an["redes"]), an["slots"], lk["afiliados"] + lk["patrocinados"])),
             ("Organização no schema", "%s · %d sameAs" % (f["schema"]["org"] or "n/d", f["schema"]["same_as"]))]
    nomes = [("sobre", "Sobre"), ("contato", "Contato"), ("privacidade", "Privacidade"), ("termos", "Termos"),
             ("editorial", "Política editorial"), ("troca_frete", "Troca e frete"), ("email", "E-mail"), ("telefone", "Telefone"),
             ("whatsapp", "WhatsApp"), ("cnpj", "CNPJ"), ("endereco_schema", "Endereço"), ("conselho", "Registro em conselho")]
    h.append("<section class=\"card\"><h2>Fatos medidos por código</h2><div class=\"tw\"><table><tbody>%s</tbody></table></div>"
             "<p style=\"margin-top:14px\">%s</p></section>" % (
                 "".join("<tr><th>%s</th><td>%s</td></tr>" % (e(a), e(b)) for a, b in fatos),
                 # troca e frete só vale para loja e registro em conselho só para profissão regulamentada:
                 # ausentes, não aparecem (não são falta em site de outro tipo)
                 " ".join("<span class=\"tag %s\">%s: %s</span>" % ("bom" if r.get(k) else "med", e(t), "sim" if r.get(k) else "não")
                          for k, t in nomes if r.get(k) or k not in ("conselho", "troca_frete"))))
    h.append("<section class=\"card\"><h2>Pesquisa de reputação: buscas a rodar</h2><ul>%s</ul></section>" % "".join(
        "<li><code>%s</code></li>" % e(b) for b in G.buscas_reputacao(f)))
    h.append("<footer>%s</footer>" % e(n["aviso"]))
    return _doc("Quality Rater: " + (f.get("titulo") or f["url"]), "".join(h))


def site(linhas, rep, idx):
    julg = [(i, f, n) for i, f, n in linhas if n]
    dist = {}
    for _, _, n in julg:
        dist[n["pq"]] = dist.get(n["pq"], 0) + 1
    dom = urlparse(linhas[0][1]["url"]).netloc if linhas else ""
    mx = max(dist.values() or [1])
    h = ["<p class=\"mut\">Diagnóstico pelas Search Quality Rater Guidelines (versão de 11/09/2025)</p><h1>Site %s</h1>" % e(dom),
         "<div class=\"grid\"><div class=\"card\"><div class=\"mut\">Páginas coletadas</div><div class=\"nota\">%d</div></div>"
         "<div class=\"card\"><div class=\"mut\">Julgadas pelo rubric</div><div class=\"nota\">%d</div></div>"
         "<div class=\"card\"><div class=\"mut\">Reputação fora do site</div><div class=\"nota\" style=\"font-size:1.4rem\">%s</div></div></div>" % (
             len(linhas), len(julg), e((rep or {}).get("nivel", "não pesquisada").replace("-", " ")))]
    if dist:
        h.append("<section class=\"card\"><h2>Distribuição de Page Quality (páginas julgadas)</h2><div class=\"tw\"><table><tbody>%s</tbody></table></div></section>" % "".join(
            "<tr><th style=\"width:110px\">%s</th><td><div style=\"background:var(--ac);height:14px;border-radius:4px;width:%d%%;min-width:6px;display:inline-block;vertical-align:middle\"></div> %d</td></tr>" % (
                e(p), round(100 * dist[p] / mx), dist[p]) for p in G.PQ + ["sem nota"] if p in dist))
        h.append("<section class=\"card\"><h2>Páginas julgadas, da pior para a melhor</h2><div class=\"tw\"><table><thead><tr><th>Nota</th><th>Página</th>"
                 "<th>Motivo principal</th></tr></thead><tbody>%s</tbody></table></div></section>" % "".join(
                     "<tr><td><span class=\"tag %s\">%s</span></td><td><a href=\"p/%03d/relatorio.html\">%s</a></td><td>%s</td></tr>" % (
                         _classe_pq(n["pq_indice"]), e(n["pq"]), i, e(urlparse(f["url"]).path or "/"),
                         e((n["motivos"] or n["suspeitas"] or n["regras"] or [""])[0]))
                     for i, f, n in sorted(julg, key=lambda x: (x[2]["pq_indice"] is None, x[2]["pq_indice"] or 0))))
    cont, risco = {}, []
    for i, f, _ in linhas:
        p = G.pre_nota(f)
        risco.append((p["risco"], i, f, p))
        for a in p["alertas"]:
            a = re.sub(r"\d+% igual ao da página \d+", "quase igual a outra página", a)
            cont[a] = cont.get(a, 0) + 1
    if cont:
        h.append("<section class=\"card\"><h2>Alertas do código em todo o site</h2><div class=\"tw\"><table><thead><tr><th>Alerta</th><th>Páginas</th></tr></thead><tbody>%s</tbody></table></div></section>" % "".join(
            "<tr><td>%s</td><td>%d</td></tr>" % (e(a), c) for a, c in sorted(cont.items(), key=lambda x: -x[1])))
    h.append("<section class=\"card\"><h2>Todas as páginas, por risco medido pelo código</h2><div class=\"tw\"><table><thead><tr><th>Risco</th><th>Página</th>"
             "<th>Palavras</th><th>Alertas</th></tr></thead><tbody>%s</tbody></table></div><p class=\"mut\">O risco serve só para escolher o que julgar. Não é nota.</p></section>" % "".join(
                 "<tr><td><span class=\"tag %s\">%s</span></td><td><a href=\"%s\">%s</a></td><td>%d</td><td>%s</td></tr>" % (
                     "bom" if p["risco"] == 0 else "med" if p["risco"] <= 4 else "ruim", e(p["rotulo"]), e(f["url"]),
                     e(urlparse(f["url"]).path or "/"), f["palavras_mc"], e("; ".join(p["alertas"])))
                 for _, i, f, p in sorted(risco, key=lambda x: -x[0])))
    h.append("<footer>%s</footer>" % e(G.AVISO))
    return _doc("Quality Rater: site " + dom, "".join(h))
