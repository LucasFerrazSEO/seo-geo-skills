#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gsc-cannibalization-finder: points out Google Search Console queries where two
or more URLs of the same site split impressions, for human review.

WHAT IT DOES
    Reads a CSV with the dimensions query + page (export from the Search
    Console API, Looker Studio, BigQuery or a sheet built from the interface)
    and, for each query with 2 or more URLs above --min-impressions (default
    10) each, computes:

    - number of URLs that appear for the query;
    - split of impressions and clicks between them (%);
    - average position of each URL (weighted by impressions when the same
      query + URL appears in several rows, by date or device);
    - severity:
        HIGH   when the second URL has >= --share (default 20%) of the
               impressions of the query AND the position gap between the
               first two is under 10;
        MEDIUM when only one of the two conditions above holds;
        LOW    when none holds.

    It also groups by pair of URLs: which pairs of pages split most queries,
    with the sum of the impressions involved.

METHOD
    Columns recognized in English and in Portuguese ("Top queries", "Page",
    "Clicks", "Impressions", "CTR", "Position"), separator , or ; detected,
    decimal comma or point. In the BigQuery bulk export (columns url and
    sum_top_position), the position is computed as sum_top_position /
    impressions + 1. The CTR of the file is ignored and recomputed from
    clicks and impressions. Thresholds are adjustable defaults, not official
    Google numbers.

USAGE
    python gsc_cannibalization_finder.py export.csv
    python gsc_cannibalization_finder.py export.csv --min-impressions 50 --share 30
    python gsc_cannibalization_finder.py export.csv --brand "my brand,brand"
    python gsc_cannibalization_finder.py export.csv --csv out.csv --json out.json
    python gsc_cannibalization_finder.py export.csv --strict   # exit code 1 if there is any HIGH

LIMITATIONS
    Splitting a query is not always a problem: two URLs of the same domain in
    the same SERP can be a good result. The tool points out candidates for
    human review, it does not decide what to do. Search Console omits
    anonymized queries and rounds data; the result inherits those gaps. The
    standard export of the Search Console interface puts queries and pages in
    separate tabs, without crossing query + page, so it is not enough by
    itself.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from collections import defaultdict
from itertools import combinations


def _chave(nome: str) -> str:
    """Normalizes a column name: lowercase, no accents, no punctuation."""
    nome = unicodedata.normalize("NFKD", nome.strip().lstrip("﻿"))
    nome = "".join(c for c in nome if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", nome).strip()


ALIASES = {
    "query": {"query", "queries", "top queries", "search query", "consulta",
              "consultas", "consultas principais", "consulta de pesquisa"},
    "page": {"page", "pages", "top pages", "url", "landing page", "pagina",
             "paginas", "paginas principais", "pagina de destino"},
    "clicks": {"clicks", "url clicks", "cliques", "cliques no url"},
    "impressions": {"impressions", "impressoes"},
    "position": {"position", "average position", "avg position", "posicao",
                 "posicao media"},
    "sum_top_position": {"sum top position"},
}


def mapeia_colunas(cabecalho: list[str]) -> dict[str, int]:
    mapa: dict[str, int] = {}
    for i, nome in enumerate(cabecalho):
        k = _chave(nome)
        for campo, nomes in ALIASES.items():
            if k in nomes and campo not in mapa:
                mapa[campo] = i
    return mapa


def para_numero(valor: str, decimal: str = "auto") -> float:
    """Converts '1.234', '1,234', '11,3', '5,6%' or '3.0' to float."""
    s = (valor or "").strip().replace("%", "").replace(" ", "").replace(" ", "")
    if not s or s in {"-", "--"}:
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


def le_csv(caminho: str) -> tuple[list[str], list[list[str]]]:
    if caminho == "-":
        texto = sys.stdin.read()
    else:
        with open(caminho, encoding="utf-8-sig", newline="") as fh:
            texto = fh.read()
    linhas = [l for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if not linhas:
        return [], []
    amostra = "\n".join(linhas[:5])
    sep = ";" if amostra.count(";") > amostra.count(",") else ","
    if "\t" in linhas[0] and linhas[0].count("\t") > linhas[0].count(sep):
        sep = "\t"
    leitor = list(csv.reader(io.StringIO("\n".join(linhas)), delimiter=sep))
    return leitor[0], leitor[1:]


def agrega(cabecalho, linhas, decimal, marcas):
    mapa = mapeia_colunas(cabecalho)
    faltam = [c for c in ("query", "page", "impressions") if c not in mapa]
    if "position" not in mapa and "sum_top_position" not in mapa:
        faltam.append("position")
    if faltam:
        raise ValueError(
            "required column(s) not found: " + ", ".join(faltam)
            + ". Header read: " + " | ".join(cabecalho)
            + ". The file needs the dimensions query + page together "
              "(API, Looker Studio or BigQuery).")
    # (query, page) -> [clicks, impressions, sum of position*impressions]
    dados: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0])
    marcas_excluidas = 0
    for row in linhas:
        if len(row) <= max(mapa.values()):
            continue
        q = row[mapa["query"]].strip()
        p = row[mapa["page"]].strip()
        if not q or not p:
            continue
        ql = q.lower()
        if marcas and any(m in ql for m in marcas):
            marcas_excluidas += 1
            continue
        impr = para_numero(row[mapa["impressions"]], decimal)
        cliques = para_numero(row[mapa["clicks"]], decimal) if "clicks" in mapa else 0.0
        if "sum_top_position" in mapa:
            soma_pos = para_numero(row[mapa["sum_top_position"]], decimal) + impr
        else:
            soma_pos = para_numero(row[mapa["position"]], decimal) * impr
        d = dados[(q, p)]
        d[0] += cliques
        d[1] += impr
        d[2] += soma_pos
    return dados, marcas_excluidas


def analisa(dados, min_impr, share_min):
    por_consulta: dict[str, list[dict]] = defaultdict(list)
    for (q, p), (cl, im, sp) in dados.items():
        por_consulta[q].append({"page": p, "clicks": cl, "impressions": im,
                                "position": (sp / im) if im else 0.0})
    achados = []
    pares: dict[tuple[str, str], dict] = {}
    for q, urls in por_consulta.items():
        validas = [u for u in urls if u["impressions"] >= min_impr]
        if len(validas) < 2:
            continue
        validas.sort(key=lambda u: (-u["impressions"], u["position"]))
        tot_i = sum(u["impressions"] for u in validas)
        tot_c = sum(u["clicks"] for u in validas)
        for u in validas:
            u["impressions_pct"] = round(100 * u["impressions"] / tot_i, 1) if tot_i else 0.0
            u["clicks_pct"] = round(100 * u["clicks"] / tot_c, 1) if tot_c else 0.0
            u["position"] = round(u["position"], 1)
        segunda = validas[1]["impressions_pct"]
        gap = abs(validas[0]["position"] - validas[1]["position"])
        cond_share = segunda >= share_min
        cond_pos = gap < 10
        sev = "HIGH" if (cond_share and cond_pos) else ("MEDIUM" if (cond_share or cond_pos) else "LOW")
        achados.append({"query": q, "severity": sev, "urls_count": len(validas),
                        "impressions": tot_i, "clicks": tot_c,
                        "second_url_share_pct": segunda,
                        "position_gap": round(gap, 1), "urls": validas})
        for a, b in combinations(sorted(u["page"] for u in validas), 2):
            par = pares.setdefault((a, b), {"page_a": a, "page_b": b, "queries": 0,
                                            "high": 0, "impressions": 0.0, "examples": []})
            par["queries"] += 1
            par["high"] += sev == "HIGH"
            par["impressions"] += sum(u["impressions"] for u in validas if u["page"] in (a, b))
            if len(par["examples"]) < 3:
                par["examples"].append(q)
    ordem = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    achados.sort(key=lambda a: (ordem[a["severity"]], -a["impressions"]))
    lista_pares = sorted(pares.values(), key=lambda p: (-p["queries"], -p["high"], -p["impressions"]))
    return achados, lista_pares


def _fmt(n: float) -> str:
    return f"{int(round(n)):,}"


def _dec(n: float, largura: int = 0) -> str:
    """Number with one decimal place."""
    return f"{n:{largura}.1f}"


def escreve_csv(destino: str, achados) -> None:
    fh = sys.stdout if destino == "-" else open(destino, "w", encoding="utf-8", newline="")
    try:
        w = csv.writer(fh)
        w.writerow(["query", "severity", "urls_count", "second_url_share_pct", "position_gap",
                    "page", "clicks", "impressions", "impressions_pct", "clicks_pct", "position"])
        for a in achados:
            for u in a["urls"]:
                w.writerow([a["query"], a["severity"], a["urls_count"], a["second_url_share_pct"],
                            a["position_gap"], u["page"], int(u["clicks"]), int(u["impressions"]),
                            u["impressions_pct"], u["clicks_pct"], u["position"]])
    finally:
        if fh is not sys.stdout:
            fh.close()


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Point out Search Console queries split between 2+ URLs of the same site.")
    ap.add_argument("arquivo", metavar="file", help="CSV with query + page (or '-' for standard input)")
    ap.add_argument("--min-impressions", type=float, default=10,
                    help="minimum impressions of each URL to count in the query (default 10)")
    ap.add_argument("--share", type=float, default=20,
                    help="minimum %% of impressions of the second URL for severity HIGH (default 20)")
    ap.add_argument("--brand", default="",
                    help="brand terms separated by comma; queries that contain them are excluded")
    ap.add_argument("--top", type=int, default=20, help="how many queries and pairs to show (default 20)")
    ap.add_argument("--decimal", choices=["auto", "comma", "dot"], default="auto",
                    help="decimal separator of the numbers (default: automatic detection)")
    ap.add_argument("--csv", metavar="FILE", help="write one row per query + URL ('-' for the screen)")
    ap.add_argument("--json", metavar="FILE", help="write queries and pairs to JSON ('-' for the screen)")
    ap.add_argument("--strict", action="store_true",
                    help="exit code 1 if there is any HIGH query (default: report only)")
    args = ap.parse_args()
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass

    try:
        cabecalho, linhas = le_csv(args.arquivo)
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)
    if not cabecalho:
        print("Empty file.", file=sys.stderr)
        sys.exit(2)

    marcas = [m.strip().lower() for m in args.brand.split(",") if m.strip()]
    try:
        dados, excluidas = agrega(cabecalho, linhas, args.decimal, marcas)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)

    achados, pares = analisa(dados, args.min_impressions, args.share)
    cont = {s: sum(a["severity"] == s for a in achados) for s in ("HIGH", "MEDIUM", "LOW")}
    consultas = len({q for q, _ in dados})

    if args.csv:
        escreve_csv(args.csv, achados)
    if args.json:
        saida = json.dumps({"queries": achados, "pairs": pares}, ensure_ascii=False, indent=2)
        if args.json == "-":
            print(saida)
        else:
            with open(args.json, "w", encoding="utf-8") as fh:
                fh.write(saida)
    if "-" in (args.csv, args.json):
        sys.exit(1 if (args.strict and cont["HIGH"]) else 0)

    print(f"\n=== gsc-cannibalization-finder: {args.arquivo} ===")
    print(f"{len(linhas)} row(s) read, {consultas} distinct query(ies)"
          + (f", {excluidas} brand row(s) excluded" if marcas else ""))
    print(f"Criterion: 2+ URLs with >= {args.min_impressions:g} impressions each | "
          f"HIGH = 2nd URL >= {args.share:g}% of impressions and position gap < 10")
    print(f"{len(achados)} split query(ies) | HIGH {cont['HIGH']} | "
          f"MEDIUM {cont['MEDIUM']} | LOW {cont['LOW']} | {len(pares)} pair(s) of URLs\n")

    if not achados:
        print("  No query split between URLs with these thresholds.")
    for a in achados[:args.top]:
        print(f"  {a['severity']:<6}  \"{a['query']}\"  {a['urls_count']} URLs, "
              f"{_fmt(a['impressions'])} impr., 2nd URL with {_dec(a['second_url_share_pct'])}%, "
              f"position gap {_dec(a['position_gap'])}")
        for u in a["urls"]:
            print(f"           {_dec(u['impressions_pct'], 5)}% impr. {_dec(u['clicks_pct'], 5)}% clicks  "
                  f"pos. {_dec(u['position'], 5)}  {u['page']}")
    if len(achados) > args.top:
        print(f"  ... {len(achados) - args.top} more query(ies) (use --top or --csv)")

    if pares:
        print("\n-- URL PAIRS THAT SPLIT MOST QUERIES --")
        for p in pares[:args.top]:
            print(f"  {p['queries']} query(ies), {p['high']} HIGH, {_fmt(p['impressions'])} impr.")
            print(f"      {p['page_a']}\n      {p['page_b']}")
            print("      e.g. " + "; ".join(p["examples"]))

    print("\n(A split query is not always a problem: two URLs of the same site in the SERP "
          "can be a good sign. Human review decides.)")
    sys.exit(1 if (args.strict and cont["HIGH"]) else 0)


if __name__ == "__main__":
    main()
