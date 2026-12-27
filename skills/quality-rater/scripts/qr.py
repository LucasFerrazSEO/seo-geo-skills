#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qr.py: rate a page or a site against Google's Search Quality Rater Guidelines.

Every measurement and rule runs here; the model only answers the closed rubric.
The stdout is always short: page content stays in files.

  qr.py collect --url U [--url U2 ...] | --list file.txt | --sitemap U | --site domain | --html file --url U
                [--out DIR] [--locale pt-BR] [--query "term"] [--max N] [--delay 1.0] [--cap 12000] [--redo]
  qr.py triage     [--out DIR]           code-only table + suggested sample to judge (site mode)
  qr.py rubric                           the compact rubric (read once per session)
  qr.py sheet ID [ID ...] [--out DIR]    what the model reads of each page
  qr.py answer ID "k=v k=v ..." | --from file.txt   validates and saves the model's answers
  qr.py reputation --level N --sources "..."        records the site reputation (once per domain)
  qr.py rate [ID ... | --all] [--out DIR]           applies the rules, saves rating + report
  qr.py report [--out DIR]                          site summary (md + html)

The default locale is pt-BR: pass --locale en-US (or another) for pages in other languages.
The former Portuguese command and flag names still work as aliases.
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


# ------------------------------------------------------------------ utilities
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
    return _ler(os.path.join(out, "index.json"), {"pages": [], "locale": "pt-BR"})


def decode_html(raw: bytes, content_type: str = "") -> str:
    """Page bytes to text. Uses the charset of the HTTP header, then the one in the
    first 2048 bytes of the HTML. With none, or with Latin-1 (often a server default
    that is wrong), tries UTF-8 and falls back to Windows-1252."""
    m = re.search(r"charset\s*=\s*[\"']?([\w.:-]+)", content_type or "", re.I)
    if m:
        name = m.group(1).lower()
    else:
        m = re.search(rb"<meta[^>]+charset\s*=\s*[\"']?([\w.:-]+)", raw[:2048], re.I)
        name = m.group(1).decode("ascii", "replace").lower() if m else ""
    if name and name not in ("iso-8859-1", "latin1", "latin-1", "windows-1252", "cp1252", "us-ascii"):
        try:
            return raw.decode(name, "replace").lstrip("\ufeff")
        except LookupError:
            pass
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def _baixar(url):
    try:
        import requests
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.6"}, timeout=30)
        return r.status_code, r.url, dict(r.headers), decode_html(r.content, r.headers.get("Content-Type", ""))
    except ImportError:
        from urllib.request import Request, urlopen
        from urllib.error import HTTPError
        try:
            with urlopen(Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                return r.status, r.geturl(), dict(r.headers), decode_html(r.read(), r.headers.get("Content-Type", ""))
        except HTTPError as e:
            return e.code, url, dict(e.headers), decode_html(e.read(), e.headers.get("Content-Type", ""))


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


# --------------------------------------------------------------------- collect
def cmd_coletar(a):
    out = a.out
    idx = _indice(out)
    idx["locale"] = a.locale
    idx.pop("query", None)  # older folders kept one query for every page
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
        sys.exit("no URL given")
    por_url = {p["url"]: p for p in idx["pages"]}
    novos = 0
    for n, u in enumerate(urls):
        reg = por_url.get(u)
        troca_query = bool(reg and a.query and a.query != reg.get("query"))
        if reg and not a.refazer and not troca_query and os.path.exists(os.path.join(_pasta(out, reg["id"]), "facts.json")):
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
                print("ERROR %s %s" % (u, str(e)[:80]))
                continue
        novos += 1
        if not reg:
            reg = {"id": len(idx["pages"]) + 1, "url": u}
            idx["pages"].append(reg)
            por_url[u] = reg
        pasta = _pasta(out, reg["id"])
        fatos, bl, mc, afirm = S.extrair(html, final, st, cab, a.locale, a.teto, a.afirmacoes)
        fatos["requested_url"] = u
        fatos["collected"] = date.today().isoformat()
        h = hashlib.sha1(S.mc_texto(bl).encode("utf-8")).hexdigest()[:12]
        mudou = reg.get("hash") != h or troca_query
        reg.update(hash=h, status=st, words=fatos["mc_words"])
        if a.query:  # query per page: allows different queries in the same folder
            reg["query"] = a.query
        _gravar(os.path.join(pasta, "facts.json"), fatos)
        _gravar(os.path.join(pasta, "mc.txt"), S.mc_texto(bl))
        _gravar(os.path.join(pasta, "sheet.txt"), R.ficha(reg["id"], fatos, mc, afirm, reg.get("query")))
        _gravar(os.path.join(pasta, "claims.json"), afirm)
        _gravar(os.path.join(pasta, "sk.json"), G.esboco(S.mc_texto(bl)))
        with gzip.open(os.path.join(pasta, "page.html.gz"), "wt", encoding="utf-8") as f:
            f.write(html)
        if mudou:  # new content or a new query invalidates the old judgement
            for velho in ("answer.json", "rating.json"):
                try:
                    os.remove(os.path.join(pasta, velho))
                except OSError:
                    pass
        print("%d | %s | %s | %d words | code check: %s%s" % (reg["id"], st, u[:90], fatos["mc_words"],
                                                     G.pre_nota(fatos)["label"], "" if mudou else " | unchanged"))
    _gravar(os.path.join(out, "index.json"), idx)
    print("collected %d of %d | folder %s" % (novos, len(urls), out))


# --------------------------------------------------------------------- triage
def cmd_triagem(a):
    idx = _indice(a.out)
    linhas, fat = [], {}
    for p in idx["pages"]:
        f = _ler(os.path.join(_pasta(a.out, p["id"]), "facts.json"))
        if f:
            fat[p["id"]] = f
    if not fat:
        sys.exit("no collected page in %s: run collect first" % a.out)
    dup = G.quase_iguais({i: _ler(os.path.join(_pasta(a.out, i), "sk.json"), []) for i in fat})
    grupos = {}
    for i, f in fat.items():
        pre = G.pre_nota(f, dup.get(i))
        seg = [s for s in urlparse(f["url"]).path.split("/") if s]
        g = "/" + (seg[0] if len(seg) > 1 else "") + ("/*" if len(seg) > 1 else "(root)")
        grupos.setdefault(g, []).append((pre["risk"], i))
        linhas.append({"id": i, "url": f["url"], "group": g, "status": f["status"], "mc_words": f["mc_words"],
                       "risk": pre["risk"], "risk_label": pre["label"], "alerts": "; ".join(pre["alerts"]),
                       "similar_to": dup.get(i, {}).get("with", ""), "similarity": dup.get(i, {}).get("j", "")})
    amostra = set()
    for g, itens in grupos.items():
        itens.sort(reverse=True)
        amostra.add(itens[0][1])                      # highest risk in the group
        amostra.add(itens[len(itens) // 2][1])        # the median (typical page of the template)
    amostra |= {l["id"] for l in linhas if l["risk"] >= a.corte}
    for l in linhas:
        l["judge"] = "yes" if l["id"] in amostra else ""
    linhas.sort(key=lambda l: -l["risk"])
    cam = os.path.join(a.out, "triage.csv")
    os.makedirs(a.out, exist_ok=True)
    with open(cam, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader()
        w.writerows(linhas)
    print("%d page(s) | %d group(s) | %d with alerts | %d nearly identical | table %s" % (
        len(linhas), len(grupos), sum(1 for l in linhas if l["alerts"]), sum(1 for l in linhas if l["similar_to"]), cam))
    for g, itens in sorted(grupos.items(), key=lambda x: -len(x[1])):
        print("  %-40s %3d page(s) | max risk %d" % (g[:40], len(itens), itens[0][0]))
    print("judge (ids): " + " ".join(str(i) for i in sorted(amostra)))


# ------------------------------------------------------- rubric, sheet, answer
def cmd_rubric(a):
    print(R.rubric_compacto())


def cmd_ficha(a):
    for i in a.ids:
        try:
            with open(os.path.join(_pasta(a.out, i), "sheet.txt"), encoding="utf-8") as f:
                print(f.read())
        except OSError:
            print("== %d has no sheet (run collect)" % i)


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
        afirm = _ler(os.path.join(_pasta(a.out, i), "claims.json"), [])
        ix = _indice(a.out)
        tem_q = any(p.get("query") for p in ix["pages"] if p["id"] == i)
        resp, erros = R.ler_resposta(linha, len(afirm), tem_q)
        if erros:
            print("%d REFUSED: %s" % (i, "; ".join(erros)))
            continue
        _gravar(os.path.join(_pasta(a.out, i), "answer.json"), resp)
        print("%d ok (%d answers)" % (i, len(resp["r"])))


def cmd_reputacao(a):
    a.nivel = G.REP_ALIAS.get(a.nivel, a.nivel)
    if a.nivel not in G.REPUTACAO:
        sys.exit("level: " + " | ".join(G.REPUTACAO))
    _gravar(os.path.join(a.out, "reputation.json"), {"level": a.nivel, "sources": a.fontes, "date": date.today().isoformat()})
    print("reputation recorded: " + a.nivel)


# ----------------------------------------------------------------------- rate
def cmd_notar(a):
    idx = _indice(a.out)
    rep = _ler(os.path.join(a.out, "reputation.json"))
    ids = a.ids or [p["id"] for p in idx["pages"]]
    fat = {i: _ler(os.path.join(_pasta(a.out, i), "facts.json")) for i in ids}
    dup = G.quase_iguais({p["id"]: _ler(os.path.join(_pasta(a.out, p["id"]), "sk.json"), []) for p in idx["pages"]})
    for i in ids:
        f = fat[i]
        resp = _ler(os.path.join(_pasta(a.out, i), "answer.json"))
        if not f:
            continue
        if not resp:
            if a.ids:
                print("%d has no rubric answer: code check only, %s" % (i, G.pre_nota(f, dup.get(i))["label"]))
            continue
        afirm = _ler(os.path.join(_pasta(a.out, i), "claims.json"), [])
        q = next((p.get("query") for p in idx["pages"] if p["id"] == i), None)
        nota = G.notar(f, resp, rep, dup.get(i), afirm, q)
        _gravar(os.path.join(_pasta(a.out, i), "rating.json"), nota)
        nota["reputation_sources"] = (rep or {}).get("sources")
        _gravar(os.path.join(_pasta(a.out, i), "report.md"), G.relatorio_md(f, nota))
        _gravar(os.path.join(_pasta(a.out, i), "report.html"), H.pagina(f, nota))
        print("%d | PQ %s%s | %s | %s" % (i, nota["pq"], (" | NM " + nota["nm"]) if nota.get("nm") else "",
                                         f["url"][:70], "; ".join(nota["reasons"][:2])[:160]))
        if a.ids:
            print("   report: " + os.path.join(_pasta(a.out, i), "report.html"))


def cmd_relatorio(a):
    idx = _indice(a.out)
    linhas = []
    for p in idx["pages"]:
        f = _ler(os.path.join(_pasta(a.out, p["id"]), "facts.json"))
        n = _ler(os.path.join(_pasta(a.out, p["id"]), "rating.json"))
        if f:
            linhas.append((p["id"], f, n))
    md, resumo = G.relatorio_site(linhas, _ler(os.path.join(a.out, "reputation.json")), idx)
    cam = os.path.join(a.out, "site-report.md")
    _gravar(cam, md)
    cam = os.path.join(a.out, "site-report.html")
    _gravar(cam, H.site(linhas, _ler(os.path.join(a.out, "reputation.json")), idx))
    print(resumo)
    print("report: " + cam)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def novo(nome, antigo, fn, ajuda):  # "antigo" is the former Portuguese name, kept as an alias
        p = sub.add_parser(nome, aliases=[antigo] if antigo else [], help=ajuda, description=ajuda)
        p.add_argument("--out", metavar="DIR", default=PADRAO_OUT, help="working folder (default: %(default)s)")
        p.set_defaults(fn=fn)
        return p

    p = novo("collect", "coletar", cmd_coletar, "download or read pages and extract facts and sheets")
    p.add_argument("--url", action="append", help="page URL (repeatable)")
    p.add_argument("--list", "--lista", dest="lista", metavar="FILE", help="text file with one URL per line")
    p.add_argument("--sitemap", help="sitemap URL")
    p.add_argument("--site", help="domain: finds the sitemap by itself")
    p.add_argument("--html", metavar="FILE", help="read this local HTML instead of downloading --url")
    p.add_argument("--locale", default="pt-BR", help="locale of the rating task (default: %(default)s)")
    p.add_argument("--query", help="search query, for the Needs Met rating")
    p.add_argument("--max", type=int, help="maximum number of URLs")
    p.add_argument("--delay", "--pausa", dest="pausa", metavar="SECONDS", type=float, default=1.0,
                   help="seconds between downloads (default: %(default)s)")
    p.add_argument("--cap", "--teto", dest="teto", metavar="N", type=int, default=12000,
                   help="maximum characters of Main Content in the sheet (default: %(default)s)")
    p.add_argument("--claims", "--afirmacoes", dest="afirmacoes", metavar="N", type=int, default=12,
                   help="maximum claims listed for the accuracy check (default: %(default)s)")
    p.add_argument("--redo", "--refazer", dest="refazer", action="store_true", help="collect again URLs already collected")
    p = novo("triage", "triagem", cmd_triagem, "code-only risk table and the sample to judge")
    p.add_argument("--cutoff", "--corte", dest="corte", metavar="RISK", type=int, default=3,
                   help="risk from which a page always enters the sample (default: %(default)s)")
    novo("rubric", None, cmd_rubric, "print the rubric")
    p = novo("sheet", "ficha", cmd_ficha, "print the sheet of each page")
    p.add_argument("ids", type=int, nargs="+", metavar="ID")
    p = novo("answer", "responder", cmd_responder, "validate and save rubric answers")
    p.add_argument("id", type=int, nargs="?", metavar="ID")
    p.add_argument("linha", nargs="*", metavar="k=v", help="answer line: \"k=v k=v ... | note\"")
    p.add_argument("--from", "--de", dest="de", metavar="FILE", help="file with one \"ID: k=v ... | note\" per line")
    p = novo("reputation", "reputacao", cmd_reputacao, "record the site reputation")
    p.add_argument("--level", "--nivel", dest="nivel", metavar="LEVEL", required=True, help=" | ".join(G.REPUTACAO))
    p.add_argument("--sources", "--fontes", dest="fontes", metavar="URLS", default="", help="URLs that support the level")
    p = novo("rate", "notar", cmd_notar, "apply the rules and write rating and report")
    p.add_argument("ids", type=int, nargs="*", metavar="ID", help="pages to rate (none: every judged page)")
    p.add_argument("--all", "--todas", dest="todas", action="store_true", help="every judged page (the default without IDs)")
    novo("report", "relatorio", cmd_relatorio, "write the site report")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a.fn(a)


if __name__ == "__main__":
    main()
