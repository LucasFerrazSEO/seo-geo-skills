#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""serp-dominant-type: suggest the dominant page type in the top 10 of a search.

Input: one or more JSON files in the Serper format ({"organic": [{"link": ..., "title": ...}]}).

    python serp_dominant_type.py search.json [other.json ...]

Classifies each result, by URL and title, as: directory or marketplace, list or comparison,
tool, glossary, long guide, post, local page, service. What does not fit is "n/a". Bands
(convention of the author, no external source): 6 or more = consensus, 4 or 5 = mixed, 3 or
fewer = fragmented.

It is a HEURISTIC by URL and title, with patterns written mostly for Brazilian results: check
by hand before deciding anything. Standard library only, Python 3.9+.
"""
import argparse
import collections
import json
import os
import re
import sys

DIRETORIOS = ("clutch.co", "getninjas", "workana", "99freelas", "sortlist", "goodfirms",
              "reclameaqui", "apontador", "yelp", "guiamais", "telelistas", "econodata", "cnpj.",
              "linkedin.com", "facebook.com", "instagram.com", "google.com/maps", "doctoralia",
              "jusbrasil", "solutudo", "empresaqui", "casadosdados")
CIDADES = ("belo-horizonte", "belo horizonte", "sao-paulo", "são paulo", "rio-de-janeiro",
           "rio de janeiro", "curitiba", "porto-alegre", "porto alegre", "brasilia", "brasília",
           "salvador", "fortaleza", "recife", "goiania", "goiânia", "campinas", "manaus",
           "florianopolis", "florianópolis", "vitoria", "vitória")
# Service: site root or path with a generic commercial word (nothing niche).
SERVICO = r"(servico|servicos|services?|solucoes|solutions|planos|precos|pricing|orcamento|contato|agencia|agency|consultoria|consulting)"


def classificar(link, titulo):
    u = (link or "").lower()
    t = (titulo or "").lower()
    caminho = re.sub(r"^https?://[^/]+", "", u).split("?")[0].strip("/")
    if any(x in u for x in DIRETORIOS):
        return "directory or marketplace"
    if re.search(r"\b(\d+|top)\s+(melhores|maiores|principais)\b|\bmelhores\b|\branking\b|\bvs\.?\b| x |compar", t):
        return "list or comparison"
    if re.search(r"/(ferramenta|ferramentas|tools?|gerador|calculadora|checker)\b", u) or \
       re.search(r"\b(gerador|calculadora|checker|ferramenta grátis|ferramenta gratuita|online grátis)\b", t):
        return "tool"
    if "wikipedia.org" in u or re.search(r"/(glossario|dicionario|significado|definicao)\b", u) or \
       re.search(r"^o que (é|e) |: o que (é|e)|significado", t):
        return "glossary"
    if re.search(r"guia (completo|definitivo|prático|pratico)|passo a passo", t):
        return "long guide"
    if re.search(r"/(blog|artigos?|noticias?|news|conteudos?)/", "/" + caminho + "/") or re.search(r"/20\d\d/", u):
        return "post"
    if any(c in u or c in t for c in CIDADES):
        return "local page"
    if caminho == "" or re.search(SERVICO, caminho):
        return "service"
    return "n/a"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("arquivos", metavar="file", nargs="+", help="JSON file(s) with the results of a search")
    a = ap.parse_args()
    for f in a.arquivos:
        try:
            with open(f, encoding="utf-8") as fh:
                org = json.load(fh).get("organic", [])[:10]
        except (OSError, ValueError, AttributeError) as e:
            print(f"ERROR {f}: {e}", file=sys.stderr)
            sys.exit(2)
        tipos = [classificar(o.get("link"), o.get("title")) for o in org if isinstance(o, dict)]
        cont = collections.Counter(t for t in tipos if t != "n/a")
        nome = os.path.splitext(os.path.basename(f))[0]
        if not cont:
            print(f"{nome}: no classification possible ({len(tipos)} results)")
            continue
        tipo, n = cont.most_common(1)[0]
        banda = "consensus" if n >= 6 else "mixed" if n >= 4 else "fragmented"
        detalhe = ", ".join(f"{t} {c}" for t, c in cont.most_common())
        nd = tipos.count("n/a")
        print(f"{nome}: {tipo} {n}/10 ({banda}) | {detalhe}" + (f" | n/a {nd} (classify by hand)" if nd else ""))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    main()
