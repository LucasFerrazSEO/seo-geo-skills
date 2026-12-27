#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qr.py — diagnóstico de página ou site pelas Search Quality Rater Guidelines do Google.

Tudo o que é medição e regra roda aqui; o modelo só responde o rubric fechado.
O stdout é sempre curto: conteúdo de página fica em arquivo.

  qr.py coletar --url U [--url U2 ...] | --lista arq.txt | --sitemap U | --site dominio | --html arq --url U
                [--out DIR] [--locale pt-BR] [--query "termo"] [--max N] [--pausa 1.0] [--teto 12000] [--refazer]
  qr.py triagem   [--out DIR]            tabela só de código + amostra sugerida para julgamento (modo site)
  qr.py rubric                           o rubric compacto (ler uma vez por sessão)
  qr.py ficha ID [ID ...] [--out DIR]    o que o modelo lê de cada página
  qr.py responder ID "k=v k=v ..." | --de arq.txt   grava e valida as respostas do modelo
  qr.py reputacao --nivel N --fontes "..."          registra a reputação do site (uma vez por domínio)
  qr.py notar [ID ... | --todas] [--out DIR]        aplica as regras e grava nota + relatório
  qr.py relatorio [--out DIR]                       consolidado do site (md + csv)
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import sys
import time
from datetime import date
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qr_sinais as S  # noqa: E402
import qr_rubric as R  # noqa: E402
import qr_regras as G  # noqa: E402
import qr_html as H  # noqa: E402

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36 quality-rater/1"
PADRAO_OUT = "_qr"


# ------------------------------------------------------------------ utilidades
def _ler(p, padrao=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return padrao


def _gravar(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f, ensure_ascii=False, indent=0, separators=(",", ":"))
    os.replace(tmp, p)


def _pasta(out, i):
    return os.path.join(out, "p", "%03d" % i)


def _indice(out):
    return _ler(os.path.join(out, "indice.json"), {"paginas": [], "locale": "pt-BR"})


def _baixar(url):
    try:
        import requests
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.6"}, timeout=30)
        r.encoding = r.apparent_encoding if (r.encoding or "").lower() in ("iso-8859-1", "") else r.encoding
        return r.status_code, r.url, dict(r.headers), r.text
    except ImportError:
        from urllib.request import Request, urlopen
        from urllib.error import HTTPError
        try:
            with urlopen(Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                return r.status, r.geturl(), dict(r.headers), r.read().decode("utf-8", "replace")
        except HTTPError as e:
            return e.code, url, dict(e.headers), e.read().decode("utf-8", "replace")


def _sitemap(url, visto=None, teto=5000):
    visto = visto if visto is not None else set()
    if url in visto:
        return []
    visto.add(url)
    st, _, _, xml = _baixar(url)
    if st != 200:
        return []
    locs = [x.strip() for x in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>", xml, re.S)]
    if "<sitemapindex" in xml:
        urls = []
        for l in locs:
            urls += _sitemap(l, visto, teto)
            if len(urls) >= teto:
                break
        return urls
    return locs


def _urls_do_site(dominio):
    base = dominio if dominio.startswith("http") else "https://" + dominio
    base = base.rstrip("/")
    cand = [base + "/sitemap_index.xml", base + "/sitemap.xml", base + "/wp-sitemap.xml"]
    st, _, _, robots = _baixar(base + "/robots.txt")
    if st == 200:
        cand = re.findall(r"(?im)^sitemap:\s*(\S+)", robots) + cand
    for c in cand:
        u = _sitemap(c)
        if u:
            return u
    return []


# --------------------------------------------------------------------- coletar
def cmd_coletar(a):
    out = a.out
    idx = _indice(out)
    idx["locale"] = a.locale
    if a.query:
        idx["query"] = a.query
    urls = list(a.url or [])
    if a.lista:
        with open(a.lista, encoding="utf-8") as f:
            urls += [l.strip() for l in f if l.strip() and not l.startswith("#")]
    if a.sitemap:
        urls += _sitemap(a.sitemap)
    if a.site:
        urls += _urls_do_site(a.site)
    urls = list(dict.fromkeys(urls))
    if a.max:
        urls = urls[:a.max]
    if not urls:
        sys.exit("nenhuma URL")
    por_url = {p["url"]: p for p in idx["paginas"]}
    novos = 0
    for n, u in enumerate(urls):
        reg = por_url.get(u)
        if reg and not a.refazer and os.path.exists(os.path.join(_pasta(out, reg["id"]), "fatos.json")):
            continue
        if a.html:
            with open(a.html, encoding="utf-8", errors="replace") as f:
                st, final, cab, html = 200, u, {}, f.read()
        else:
            if novos and a.pausa:
                time.sleep(a.pausa)
            try:
                st, final, cab, html = _baixar(u)
            except Exception as e:  # noqa: BLE001
                print("ERRO %s %s" % (u, str(e)[:80]))
                continue
        novos += 1
        if not reg:
            reg = {"id": len(idx["paginas"]) + 1, "url": u}
            idx["paginas"].append(reg)
            por_url[u] = reg
        pasta = _pasta(out, reg["id"])
        fatos, bl, mc, afirm = S.extrair(html, final, st, cab, a.locale, a.teto, a.afirmacoes)
        fatos["url_pedida"] = u
        fatos["coletado"] = date.today().isoformat()
        h = hashlib.sha1(S.mc_texto(bl).encode("utf-8")).hexdigest()[:12]
        mudou = reg.get("hash") != h
        reg.update(hash=h, status=st, pal=fatos["palavras_mc"])
        if a.query:  # query por página: coletas com queries diferentes na mesma pasta (v0.1.1)
            reg["query"] = a.query
        _gravar(os.path.join(pasta, "fatos.json"), fatos)
        _gravar(os.path.join(pasta, "mc.txt"), S.mc_texto(bl))
        _gravar(os.path.join(pasta, "ficha.txt"), R.ficha(reg["id"], fatos, mc, afirm, a.query or idx.get("query")))
        _gravar(os.path.join(pasta, "afirm.json"), afirm)
        _gravar(os.path.join(pasta, "sk.json"), G.esboco(S.mc_texto(bl)))
        with gzip.open(os.path.join(pasta, "pagina.html.gz"), "wt", encoding="utf-8") as f:
            f.write(html)
        if mudou:  # conteúdo novo invalida o julgamento antigo
            for velho in ("resp.json", "nota.json"):
                try:
                    os.remove(os.path.join(pasta, velho))
                except OSError:
                    pass
        print("%d | %s | %s | %d pal | pré %s%s" % (reg["id"], st, u[:90], fatos["palavras_mc"],
                                                     G.pre_nota(fatos)["rotulo"], "" if mudou else " | sem mudança"))
    _gravar(os.path.join(out, "indice.json"), idx)
    print("coletadas %d de %d | pasta %s" % (novos, len(urls), out))


# --------------------------------------------------------------------- triagem
def cmd_triagem(a):
    idx = _indice(a.out)
    linhas, fat = [], {}
    for p in idx["paginas"]:
        f = _ler(os.path.join(_pasta(a.out, p["id"]), "fatos.json"))
        if f:
            fat[p["id"]] = f
    dup = G.quase_iguais({i: _ler(os.path.join(_pasta(a.out, i), "sk.json"), []) for i in fat})
    grupos = {}
    for i, f in fat.items():
        pre = G.pre_nota(f, dup.get(i))
        seg = [s for s in urlparse(f["url"]).path.split("/") if s]
        g = "/" + (seg[0] if len(seg) > 1 else "") + ("/*" if len(seg) > 1 else "(raiz)")
        grupos.setdefault(g, []).append((pre["risco"], i))
        linhas.append({"id": i, "url": f["url"], "grupo": g, "status": f["status"], "palavras_mc": f["palavras_mc"],
                       "risco": pre["risco"], "pre": pre["rotulo"], "alertas": "; ".join(pre["alertas"]),
                       "parecida_com": dup.get(i, {}).get("com", ""), "semelhanca": dup.get(i, {}).get("j", "")})
    amostra = set()
    for g, itens in grupos.items():
        itens.sort(reverse=True)
        amostra.add(itens[0][1])                      # a de maior risco do grupo
        amostra.add(itens[len(itens) // 2][1])        # a mediana (página típica do molde)
    amostra |= {l["id"] for l in linhas if l["risco"] >= a.corte}
    for l in linhas:
        l["julgar"] = "sim" if l["id"] in amostra else ""
    linhas.sort(key=lambda l: -l["risco"])
    cam = os.path.join(a.out, "triagem.csv")
    os.makedirs(a.out, exist_ok=True)
    with open(cam, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader()
        w.writerows(linhas)
    print("%d páginas | %d grupos | %d com alerta | %d quase iguais | tabela %s" % (
        len(linhas), len(grupos), sum(1 for l in linhas if l["alertas"]), sum(1 for l in linhas if l["parecida_com"]), cam))
    for g, itens in sorted(grupos.items(), key=lambda x: -len(x[1])):
        print("  %-40s %3d pág | risco máx %d" % (g[:40], len(itens), itens[0][0]))
    print("julgar (ids): " + " ".join(str(i) for i in sorted(amostra)))


# ------------------------------------------------------- rubric, ficha, resposta
def cmd_rubric(a):
    print(R.rubric_compacto())


def cmd_ficha(a):
    for i in a.ids:
        try:
            with open(os.path.join(_pasta(a.out, i), "ficha.txt"), encoding="utf-8") as f:
                print(f.read())
        except OSError:
            print("== %d sem ficha (rodar coletar)" % i)


def cmd_responder(a):
    pares = []
    if a.de:
        with open(a.de, encoding="utf-8") as f:
            for l in f:
                m = re.match(r"\s*(\d+)\s*[:|]\s*(.+)", l)
                if m:
                    pares.append((int(m.group(1)), m.group(2)))
    else:
        pares.append((a.id, " ".join(a.linha)))
    for i, linha in pares:
        afirm = _ler(os.path.join(_pasta(a.out, i), "afirm.json"), [])
        ix = _indice(a.out)
        tem_q = any(p.get("query") for p in ix["paginas"] if p["id"] == i) or bool(ix.get("query"))
        resp, erros = R.ler_resposta(linha, len(afirm), tem_q)
        if erros:
            print("%d RECUSADA: %s" % (i, "; ".join(erros)))
            continue
        _gravar(os.path.join(_pasta(a.out, i), "resp.json"), resp)
        print("%d ok (%d respostas)" % (i, len(resp["r"])))


def cmd_reputacao(a):
    if a.nivel not in G.REPUTACAO:
        sys.exit("nivel: " + " | ".join(G.REPUTACAO))
    _gravar(os.path.join(a.out, "reputacao.json"), {"nivel": a.nivel, "fontes": a.fontes, "data": date.today().isoformat()})
    print("reputação registrada: " + a.nivel)


# ----------------------------------------------------------------------- notar
def cmd_notar(a):
    idx = _indice(a.out)
    rep = _ler(os.path.join(a.out, "reputacao.json"))
    ids = a.ids or [p["id"] for p in idx["paginas"]]
    fat = {i: _ler(os.path.join(_pasta(a.out, i), "fatos.json")) for i in ids}
    dup = G.quase_iguais({p["id"]: _ler(os.path.join(_pasta(a.out, p["id"]), "sk.json"), []) for p in idx["paginas"]})
    for i in ids:
        f = fat[i]
        resp = _ler(os.path.join(_pasta(a.out, i), "resp.json"))
        if not f:
            continue
        if not resp:
            if a.ids:
                print("%d sem resposta do rubric: só pré-nota %s" % (i, G.pre_nota(f, dup.get(i))["rotulo"]))
            continue
        afirm = _ler(os.path.join(_pasta(a.out, i), "afirm.json"), [])
        q = next((p.get("query") for p in idx["paginas"] if p["id"] == i), None) or idx.get("query")
        nota = G.notar(f, resp, rep, dup.get(i), afirm, q)
        _gravar(os.path.join(_pasta(a.out, i), "nota.json"), nota)
        nota["reputacao_fontes"] = (rep or {}).get("fontes")
        _gravar(os.path.join(_pasta(a.out, i), "relatorio.md"), G.relatorio_md(f, nota))
        _gravar(os.path.join(_pasta(a.out, i), "relatorio.html"), H.pagina(f, nota))
        print("%d | PQ %s%s | %s | %s" % (i, nota["pq"], (" | NM " + nota["nm"]) if nota.get("nm") else "",
                                         f["url"][:70], "; ".join(nota["motivos"][:2])[:160]))
        if a.ids:
            print("   relatório: " + os.path.join(_pasta(a.out, i), "relatorio.html"))


def cmd_relatorio(a):
    idx = _indice(a.out)
    linhas = []
    for p in idx["paginas"]:
        f = _ler(os.path.join(_pasta(a.out, p["id"]), "fatos.json"))
        n = _ler(os.path.join(_pasta(a.out, p["id"]), "nota.json"))
        if f:
            linhas.append((p["id"], f, n))
    md, resumo = G.relatorio_site(linhas, _ler(os.path.join(a.out, "reputacao.json")), idx)
    cam = os.path.join(a.out, "relatorio-site.md")
    _gravar(cam, md)
    cam = os.path.join(a.out, "relatorio-site.html")
    _gravar(cam, H.site(linhas, _ler(os.path.join(a.out, "reputacao.json")), idx))
    print(resumo)
    print("relatório: " + cam)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def novo(nome, fn):
        p = sub.add_parser(nome)
        p.add_argument("--out", default=PADRAO_OUT)
        p.set_defaults(fn=fn)
        return p

    p = novo("coletar", cmd_coletar)
    p.add_argument("--url", action="append")
    p.add_argument("--lista")
    p.add_argument("--sitemap")
    p.add_argument("--site")
    p.add_argument("--html")
    p.add_argument("--locale", default="pt-BR")
    p.add_argument("--query")
    p.add_argument("--max", type=int)
    p.add_argument("--pausa", type=float, default=1.0)
    p.add_argument("--teto", type=int, default=12000)
    p.add_argument("--afirmacoes", type=int, default=12)
    p.add_argument("--refazer", action="store_true")
    p = novo("triagem", cmd_triagem)
    p.add_argument("--corte", type=int, default=3)
    novo("rubric", cmd_rubric)
    p = novo("ficha", cmd_ficha)
    p.add_argument("ids", type=int, nargs="+")
    p = novo("responder", cmd_responder)
    p.add_argument("id", type=int, nargs="?")
    p.add_argument("linha", nargs="*")
    p.add_argument("--de")
    p = novo("reputacao", cmd_reputacao)
    p.add_argument("--nivel", required=True)
    p.add_argument("--fontes", default="")
    p = novo("notar", cmd_notar)
    p.add_argument("ids", type=int, nargs="*")
    p.add_argument("--todas", action="store_true")
    novo("relatorio", cmd_relatorio)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a.fn(a)


if __name__ == "__main__":
    main()
