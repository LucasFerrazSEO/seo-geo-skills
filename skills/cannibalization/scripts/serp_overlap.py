#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""serp-overlap: compare the organic URLs in the top 10 of two or more searches.

Input (one per search): a JSON file with a list of URLs or in the Serper format
({"organic": [{"link": ...}]}). The file name (without extension) becomes the label.

    python serp_overlap.py search-a.json search-b.json
    python serp_overlap.py a.json b.json c.json --min-shared 4

Optional, only if the environment variable SERPER_API_KEY exists (your own Serper account).
The request asks for Brazilian results in Portuguese (gl=br, hl=pt-br):
    python serp_overlap.py --fetch "query a" "query b"

Threshold (convention of the author, no external source): 4 or more shared URLs = same group,
2 or 3 = borderline, 0 or 1 = separate groups. Standard library only, Python 3.9+.
"""
import argparse
import itertools
import json
import os
import re
import sys
import urllib.request


def normalizar(u):
    u = re.sub(r"^https?://(www\.)?", "", (u or "").strip().lower())
    return u.split("#", 1)[0].split("?", 1)[0].rstrip("/")


def urls_do_json(dado):
    if isinstance(dado, dict):
        itens = dado.get("organic", [])
    else:
        itens = dado
    saida = []
    for i in itens[:10]:
        link = i.get("link") if isinstance(i, dict) else i
        if isinstance(link, str) and link.strip():
            saida.append(normalizar(link))
    return saida


def ler_arquivo(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            return urls_do_json(json.load(f))
    except (OSError, ValueError) as e:
        print(f"ERROR {caminho}: {e}", file=sys.stderr)
        sys.exit(2)


def buscar(termo):
    chave = os.environ.get("SERPER_API_KEY")
    if not chave:
        print("ERROR: --fetch requires the environment variable SERPER_API_KEY", file=sys.stderr)
        sys.exit(2)
    req = urllib.request.Request(
        "https://google.serper.dev/search",
        data=json.dumps({"q": termo, "gl": "br", "hl": "pt-br", "num": 10}).encode("utf-8"),
        headers={"X-API-KEY": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return urls_do_json(json.loads(r.read().decode("utf-8")))
    except (OSError, ValueError) as e:
        print(f"ERROR fetching '{termo}': {e}", file=sys.stderr)
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("entradas", metavar="input", nargs="+", help="JSON files (or queries, with --fetch)")
    ap.add_argument("--fetch", action="store_true", help="fetch the queries from Serper (SERPER_API_KEY)")
    ap.add_argument("--min-shared", "--minimo", dest="minimo", metavar="N", type=int, default=4, help="shared URLs for 'same group' (default 4)")
    a = ap.parse_args()
    if len(a.entradas) < 2:
        ap.error("give at least two inputs")
    lidos = {}
    for e in a.entradas:
        rotulo = e if a.fetch else os.path.splitext(os.path.basename(e))[0]
        lidos[rotulo] = buscar(e) if a.fetch else ler_arquivo(e)
        print(f"{rotulo}: {len(lidos[rotulo])} organic URLs")
    for x, y in itertools.combinations(lidos, 2):
        comuns = [u for u in lidos[x] if u in set(lidos[y])]
        n = len(comuns)
        if n >= a.minimo:
            v = "SAME GROUP (one page can serve both)"
        elif n >= 2:
            v = "BORDERLINE (decide by intent and dominant page type)"
        else:
            v = "SEPARATE GROUPS (different pages)"
        print(f"\n{x} x {y}: {n}/10 shared -> {v}")
        for u in comuns:
            print(f"  = {u}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    main()
