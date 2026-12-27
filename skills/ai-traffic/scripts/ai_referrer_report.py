#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ai-referrer-report: measures sessions and conversions that came from AI
assistants (ChatGPT, Perplexity, Gemini, Claude, Copilot and others) in a CSV
exported from Google Analytics 4, using only the source that was recorded.

WHAT IT DOES
    Reads a GA4 CSV (traffic acquisition report or exploration) with the
    dimension "Session source" or "Page referrer", optionally "Landing page",
    and the metrics sessions, engaged sessions, users and conversions ("Key
    events"). Column names in English and in Portuguese are recognized.
    Classifies each source by the open list ai_referrers.json and prints:

    - sessions, engaged sessions, users and conversions per platform
      (chatgpt, perplexity, gemini, claude, copilot, other-ai);
    - the share of each platform in the total sessions of the file;
    - the landing pages with most AI sessions (top N);
    - with --print-regex, the regular expression ready for a "matches regex"
      condition of a GA4 custom channel group.

METHOD
    Classification uses only the source or referrer value recorded by GA4,
    with no inference: the host must be equal to a domain in the list or a
    subdomain of it (www.perplexity.ai counts as perplexity.ai). Entries with
    path_prefix (e.g. the Kagi assistant at kagi.com/assistant) only classify
    when the value carries the path, which happens with the page referrer;
    with the session source, which only carries the host, the row is recorded
    as ambiguous. Comment lines of the export (#) are ignored; the separator
    , or ; and the decimal comma or point are detected.

USAGE
    python ai_referrer_report.py ga4-export.csv
    python ai_referrer_report.py ga4-export.csv --top 20
    python ai_referrer_report.py ga4-export.csv --csv platforms.csv --json report.json
    python ai_referrer_report.py --print-regex
    python ai_referrer_report.py ga4-export.csv --referrers my-list.json

LIMITATIONS
    Part of the traffic from AI arrives with no referrer (app, copied link,
    browser that strips the header) and shows up in GA4 as direct. This tool
    does not estimate that part: its number is a floor, not the total. The
    session source may come from a utm_source set by the platform itself and
    is counted as GA4 recorded it. The list of domains changes over time and
    needs review.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from urllib.parse import urlsplit

PLATAFORMAS = ("chatgpt", "perplexity", "gemini", "claude", "copilot", "other-ai")


def _chave(nome: str) -> str:
    nome = unicodedata.normalize("NFKD", nome.strip().lstrip("﻿"))
    nome = "".join(c for c in nome if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", nome).strip()


ALIASES = {
    "source": {"session source", "session source medium", "origem da sessao",
               "origem meio da sessao", "source", "source medium", "origem",
               "origem meio"},
    "referrer": {"page referrer", "referenciador da pagina", "referrer",
                 "referenciador"},
    "landing": {"landing page", "landing page query string", "pagina de destino",
                "pagina de destino string de consulta",
                "pagina de destino e string de consulta"},
    "sessions": {"sessions", "sessoes"},
    "engaged": {"engaged sessions", "sessoes engajadas", "engaged users",
                "usuarios engajados"},
    "users": {"active users", "usuarios ativos", "total users", "total de usuarios",
              "users", "usuarios"},
    "conversions": {"key events", "eventos principais", "eventos chave",
                    "conversions", "conversoes"},
}

LINHAS_TOTAL = {"total", "totals", "grand total", "totais", "total geral"}


def mapeia_colunas(cabecalho: list[str]) -> dict[str, int]:
    mapa: dict[str, int] = {}
    for i, nome in enumerate(cabecalho):
        k = _chave(nome)
        for campo, nomes in ALIASES.items():
            if k in nomes and campo not in mapa:
                mapa[campo] = i
    return mapa


def para_numero(valor: str, decimal: str = "auto") -> float:
    s = (valor or "").strip().replace("%", "").replace(" ", "").replace(" ", "")
    if not s or s in {"-", "--", "(not set)"}:
        return 0.0
    if decimal == "comma":
        s = s.replace(".", "").replace(",", ".")
    elif decimal == "dot":
        s = s.replace(",", "")
    elif "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", s) else s.replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def le_tabela(texto: str) -> tuple[list[str], list[list[str]], dict[str, int]]:
    """Splits the export into blocks (# and blank lines divide them) and returns
    the first block whose header has a source or referrer column."""
    blocos: list[list[str]] = [[]]
    for linha in texto.splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            if blocos[-1]:
                blocos.append([])
            continue
        blocos[-1].append(linha)
    for bloco in blocos:
        if len(bloco) < 1:
            continue
        amostra = "\n".join(bloco[:5])
        sep = ";" if amostra.count(";") > amostra.count(",") else ","
        if bloco[0].count("\t") > bloco[0].count(sep):
            sep = "\t"
        linhas = list(csv.reader(io.StringIO("\n".join(bloco)), delimiter=sep))
        mapa = mapeia_colunas(linhas[0])
        if ("source" in mapa or "referrer" in mapa) and "sessions" in mapa:
            return linhas[0], linhas[1:], mapa
    return [], [], {}


def carrega_lista(caminho: str) -> list[tuple[str, str, str]]:
    with open(caminho, encoding="utf-8") as fh:
        dados = json.load(fh)
    regras = []
    for plataforma, entradas in dados.get("platforms", {}).items():
        for e in entradas:
            # "outra-ia" is the name used by lists written before the English version
            plataforma = {"outra-ia": "other-ai"}.get(plataforma, plataforma)
            regras.append((e["domain"].lower().strip("."), e.get("path_prefix", ""), plataforma))
    # longest domain first: gemini.google.com before a possible google.com
    regras.sort(key=lambda r: -len(r[0]))
    return regras


def separa_host(valor: str) -> tuple[str, str]:
    v = valor.strip().lower()
    v = v.split(" / ")[0].strip()  # "chatgpt.com / referral" -> "chatgpt.com"
    if "://" in v:
        partes = urlsplit(v)
        return (partes.hostname or ""), partes.path or ""
    if "/" in v:
        host, _, resto = v.partition("/")
        return host, "/" + resto
    return v, ""


def classifica(valor: str, regras) -> tuple[str, str]:
    """Returns (platform, "") on a match, ("", "ambiguous") when only the host
    matched an entry that requires a path, or ("", "")."""
    host, caminho = separa_host(valor)
    if not host:
        return "", ""
    ambigua = False
    for dominio, prefixo, plataforma in regras:
        if host == dominio or host.endswith("." + dominio):
            if not prefixo:
                return plataforma, ""
            if caminho.startswith(prefixo):
                return plataforma, ""
            if not caminho:
                ambigua = True
    return "", ("ambiguous" if ambigua else "")


def gera_regex(regras) -> tuple[str, dict[str, str], list[str]]:
    por_plat: dict[str, list[str]] = defaultdict(list)
    fora = []
    for dominio, prefixo, plataforma in regras:
        if prefixo:
            fora.append(dominio + prefixo)
            continue
        por_plat[plataforma].append(re.escape(dominio))

    def monta(doms: list[str]) -> str:
        return r"^(.*\.)?(" + "|".join(sorted(doms)) + r")$"

    todas = [d for p in PLATAFORMAS for d in por_plat.get(p, [])]
    return monta(todas), {p: monta(por_plat[p]) for p in PLATAFORMAS if por_plat.get(p)}, fora


def _fmt(n: float) -> str:
    return f"{int(round(n)):,}"


def _pct(parte: float, todo: float) -> str:
    return (f"{100 * parte / todo:.1f}" + "%") if todo else "n/a"


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Sessions and conversions from AI assistants in a GA4 export, by recorded source only.")
    ap.add_argument("arquivo", metavar="file", nargs="?", help="CSV exported from GA4 (or '-' for standard input)")
    ap.add_argument("--referrers", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                        "ai_referrers.json"),
                    help="list of AI domains (default: ai_referrers.json next to the script)")
    ap.add_argument("--top", type=int, default=10, help="how many landing pages to show (default 10)")
    ap.add_argument("--decimal", choices=["auto", "comma", "dot"], default="auto",
                    help="decimal separator of the numbers (default: automatic detection)")
    ap.add_argument("--csv", metavar="FILE", help="write the summary per platform to CSV ('-' for the screen)")
    ap.add_argument("--json", metavar="FILE", help="write the full report to JSON ('-' for the screen)")
    ap.add_argument("--print-regex", action="store_true",
                    help="print the regex for a GA4 custom channel group and exit")
    args = ap.parse_args()
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    try:
        regras = carrega_lista(args.referrers)
    except (OSError, ValueError, KeyError) as exc:
        print(f"Could not read the list {args.referrers}: {exc}", file=sys.stderr)
        sys.exit(2)

    if args.print_regex:
        geral, por_plat, fora = gera_regex(regras)
        print("# All AI platforms (condition: Session source, matches regex)")
        print(geral)
        print("\n# Per platform")
        for p, rx in por_plat.items():
            print(f"{p}: {rx}")
        if fora:
            print("\n# Not in the regex (they depend on the referrer path, which the source does not carry): "
                  + ", ".join(fora))
        return

    if not args.arquivo:
        ap.error("give the CSV file or use --print-regex")
    try:
        if args.arquivo == "-":
            texto = sys.stdin.read()
        else:
            with open(args.arquivo, encoding="utf-8-sig", newline="") as fh:
                texto = fh.read()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    cabecalho, linhas, mapa = le_tabela(texto)
    if not cabecalho:
        print("Error: no table with a session source (or page referrer) column "
              "and a sessions column was found in the file.", file=sys.stderr)
        sys.exit(2)
    col_origem = mapa.get("referrer", mapa.get("source"))
    nome_origem = cabecalho[col_origem]

    metricas = [m for m in ("sessions", "engaged", "users", "conversions") if m in mapa]
    tot_geral = defaultdict(float)
    por_plat: dict[str, dict] = {p: defaultdict(float) for p in PLATAFORMAS}
    origens_plat: dict[str, set] = defaultdict(set)
    por_pagina: dict[str, dict] = defaultdict(lambda: defaultdict(float))
    ambiguas: dict[str, float] = defaultdict(float)
    lidas = 0

    for row in linhas:
        if len(row) <= col_origem:
            continue
        origem = row[col_origem].strip()
        if not origem or _chave(origem) in LINHAS_TOTAL:
            continue
        lidas += 1
        valores = {m: para_numero(row[mapa[m]], args.decimal) if mapa[m] < len(row) else 0.0
                   for m in metricas}
        for m, v in valores.items():
            tot_geral[m] += v
        plataforma, flag = classifica(origem, regras)
        if flag == "ambiguous":
            ambiguas[origem] += valores.get("sessions", 0.0)
        if not plataforma:
            continue
        origens_plat[plataforma].add(separa_host(origem)[0])
        for m, v in valores.items():
            por_plat[plataforma][m] += v
        if "landing" in mapa and mapa["landing"] < len(row):
            pagina = row[mapa["landing"]].strip() or "(not set)"
            for m, v in valores.items():
                por_pagina[pagina][m] += v
            por_pagina[pagina]["_" + plataforma] += valores.get("sessions", 0.0)

    tot_ia = defaultdict(float)
    for p in PLATAFORMAS:
        for m in metricas:
            tot_ia[m] += por_plat[p][m]

    resumo = []
    for p in PLATAFORMAS:
        d = por_plat[p]
        if not d.get("sessions"):
            continue
        resumo.append({"platform": p, "sources": sorted(origens_plat[p]),
                       **{m: d[m] for m in metricas},
                       "share_of_all_sessions_pct": round(100 * d["sessions"] / tot_geral["sessions"], 2)
                       if tot_geral["sessions"] else None,
                       "share_of_ai_sessions_pct": round(100 * d["sessions"] / tot_ia["sessions"], 2)
                       if tot_ia["sessions"] else None})
    resumo.sort(key=lambda r: -r["sessions"])
    paginas = sorted(({"landing_page": pg, **{m: v for m, v in d.items() if not m.startswith("_")},
                       "by_platform": {k[1:]: v for k, v in d.items() if k.startswith("_") and v}}
                      for pg, d in por_pagina.items()), key=lambda r: -r.get("sessions", 0))

    if args.csv:
        fh = sys.stdout if args.csv == "-" else open(args.csv, "w", encoding="utf-8", newline="")
        w = csv.writer(fh)
        w.writerow(["platform", *metricas, "share_of_all_sessions_pct", "share_of_ai_sessions_pct", "sources"])
        for r in resumo:
            w.writerow([r["platform"], *[int(r[m]) if float(r[m]).is_integer() else r[m] for m in metricas],
                        r["share_of_all_sessions_pct"], r["share_of_ai_sessions_pct"], " ".join(r["sources"])])
        if fh is not sys.stdout:
            fh.close()
    if args.json:
        saida = json.dumps({"file": args.arquivo, "source_column": nome_origem, "rows": lidas,
                            "totals_all": dict(tot_geral), "totals_ai": dict(tot_ia),
                            "platforms": resumo, "landing_pages": paginas,
                            "ambiguous_sources": dict(ambiguas),
                            "referrers_list_version": _versao(args.referrers)},
                           ensure_ascii=False, indent=2)
        if args.json == "-":
            print(saida)
        else:
            with open(args.json, "w", encoding="utf-8") as fh:
                fh.write(saida)
    if "-" in (args.csv, args.json):
        return

    print(f"\n=== ai-referrer-report: {args.arquivo} ===")
    print(f"Source column: \"{nome_origem}\" | {lidas} row(s) | domain list version "
          f"{_versao(args.referrers)}")
    print(f"Sessions in the file: {_fmt(tot_geral['sessions'])} | from AI: {_fmt(tot_ia['sessions'])} "
          f"({_pct(tot_ia['sessions'], tot_geral['sessions'])})"
          + (f" | AI conversions: {_fmt(tot_ia['conversions'])} of {_fmt(tot_geral['conversions'])}"
             if "conversions" in metricas else ""))

    print("\n-- PER PLATFORM --")
    if not resumo:
        print("  No session with an AI assistant as source in the file.")
    cab = f"  {'platform':<11}{'sessions':>9}{'% total':>9}{'% AI':>8}"
    if "engaged" in metricas:
        cab += f"{'engag.':>8}"
    if "users" in metricas:
        cab += f"{'users':>10}"
    if "conversions" in metricas:
        cab += f"{'conv.':>7}"
    if resumo:
        print(cab + "  sources")
    for r in resumo:
        linha = (f"  {r['platform']:<11}{_fmt(r['sessions']):>9}"
                 f"{_pct(r['sessions'], tot_geral['sessions']):>9}{_pct(r['sessions'], tot_ia['sessions']):>8}")
        if "engaged" in metricas:
            linha += f"{_fmt(r['engaged']):>8}"
        if "users" in metricas:
            linha += f"{_fmt(r['users']):>10}"
        if "conversions" in metricas:
            linha += f"{_fmt(r['conversions']):>7}"
        print(linha + "  " + ", ".join(r["sources"]))

    if "landing" in mapa and paginas:
        print(f"\n-- LANDING PAGES WITH MOST AI SESSIONS (top {args.top}) --")
        for pg in paginas[:args.top]:
            detalhe = ", ".join(f"{k} {_fmt(v)}" for k, v in
                                sorted(pg["by_platform"].items(), key=lambda kv: -kv[1]))
            conv = f", {_fmt(pg['conversions'])} conv." if "conversions" in metricas else ""
            print(f"  {_fmt(pg['sessions']):>6} sessions{conv}  {pg['landing_page']}  ({detalhe})")
    elif "landing" not in mapa:
        print("\n(No landing page column in the file: page ranking not generated.)")

    if ambiguas:
        print("\n-- AMBIGUOUS SOURCES (AI host that requires a path, not classified) --")
        for o, s in sorted(ambiguas.items(), key=lambda kv: -kv[1]):
            print(f"  {o}: {_fmt(s)} session(s)")

    print("\n(Only the source recorded by GA4. AI traffic that arrives with no referrer "
          "shows up as direct and is not estimated here: the number is a floor.)")


def _versao(caminho: str) -> str:
    try:
        with open(caminho, encoding="utf-8") as fh:
            return str(json.load(fh).get("version", "n/a"))
    except (OSError, ValueError):
        return "n/a"


if __name__ == "__main__":
    main()
