#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
faq-schema-parity-check: compares the FAQ questions visible in the HTML of a
page with the `Question` nodes declared in the `FAQPage` of the JSON-LD, and
reports differences in both directions.

WHAT IT DOES
    Extracts two lists of questions from the same page:

    1. **Visible.** Headings (H2-H4) that end in "?", located after a section
       heading such as "Perguntas frequentes" / "FAQ" (configurable with
       --faq-marker).
    2. **Schema.** The `name` of each `Question` node referenced by the
       `mainEntity`/`hasPart` of a `FAQPage` node in the JSON-LD.

    It then compares the two lists (by normalized text) and reports visible
    questions with no pair in the schema and schema questions with no visible
    pair on the page. Google stopped showing the FAQ rich result on
    2026-05-07; this check is about consistency, so that a system reading the
    markup does not use a question that no longer exists in the text.

USAGE
    python faq_schema_parity_check.py page.html
    python faq_schema_parity_check.py page.html --faq-marker "frequently asked questions,faq,common questions"

LIMITATIONS
    The visible FAQ section has to be marked by a recognizable heading (the
    default covers "perguntas frequentes", "dúvidas frequentes" and "faq"; set
    others with --faq-marker). It does not validate the content of the answer,
    only the presence and the text of the question.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

BLOCO_JSONLD = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.I | re.S,
)


def strip_tags(html: str) -> str:
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    return re.sub(r"(?s)<[^>]+>", " ", html)


def normaliza(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def chave(texto: str) -> str:
    return re.sub(r"[^\w]+", "", normaliza(texto).lower())


def perguntas_visiveis(html: str, marcadores: list[str]) -> list[str]:
    partes = re.split(r"(?is)(<h[234][^>]*>.*?</h[234]>)", html)
    perguntas: list[str] = []
    dentro_faq = False
    i = 1
    while i < len(partes):
        texto = normaliza(strip_tags(partes[i]))
        baixo = texto.lower().rstrip("?").strip()
        if any(baixo == m or baixo.startswith(m + " ") for m in marcadores):
            dentro_faq = True
        elif dentro_faq and texto.endswith("?"):
            perguntas.append(texto)
        i += 2
    return perguntas


def perguntas_schema(html: str) -> list[str]:
    perguntas: list[str] = []
    for bloco in BLOCO_JSONLD.findall(html):
        try:
            doc = json.loads(bloco)
        except json.JSONDecodeError:
            continue
        grafo = doc.get("@graph", [doc])
        ids = {n.get("@id"): n for n in grafo if isinstance(n, dict) and n.get("@id")}
        for no in grafo:
            if not isinstance(no, dict) or no.get("@type") != "FAQPage":
                continue
            partes = no.get("mainEntity") or no.get("hasPart") or []
            if isinstance(partes, dict):
                partes = [partes]
            for p in partes:
                if isinstance(p, dict) and "@id" in p and p["@id"] in ids:
                    p = ids[p["@id"]]
                if isinstance(p, dict) and p.get("name"):
                    perguntas.append(normaliza(p["name"]))
    return perguntas


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Compare FAQ questions visible in the HTML with the FAQPage in the JSON-LD."
    )
    ap.add_argument("arquivo", metavar="file", help=".html file")
    ap.add_argument("--faq-marker", "--marcador-faq", dest="marcador_faq", metavar="HEADINGS", default="perguntas frequentes,faq,dúvidas frequentes",
                     help="headings, separated by comma, that mark the start of the visible FAQ section (default: Portuguese headings and 'faq')")
    args = ap.parse_args()

    try:
        with open(args.arquivo, encoding="utf-8") as fh:
            html = fh.read()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    marcadores = [m.strip().lower() for m in args.marcador_faq.split(",") if m.strip()]
    visiveis = perguntas_visiveis(html, marcadores)
    do_schema = perguntas_schema(html)

    chaves_visiveis = {chave(p): p for p in visiveis}
    chaves_schema = {chave(p): p for p in do_schema}

    so_visivel = [p for k, p in chaves_visiveis.items() if k not in chaves_schema]
    so_schema = [p for k, p in chaves_schema.items() if k not in chaves_visiveis]

    print(f"\n=== faq-schema-parity-check: {args.arquivo} ===")
    print(f"visible: {len(visiveis)} | in schema: {len(do_schema)}\n")

    if not visiveis and not do_schema:
        print("No question found (neither visible nor in the schema). Check --faq-marker.")
        sys.exit(2)

    for p in so_visivel:
        print(f"  WARNING  visible on the page, missing from the FAQPage: \"{p[:70]}\"")
    for p in so_schema:
        print(f"  WARNING  in the FAQPage, missing from the visible page: \"{p[:70]}\"")
    if not so_visivel and not so_schema:
        print("  Full parity: every visible question is in the schema, and vice versa.")

    sys.exit(1 if (so_visivel or so_schema) else 0)


if __name__ == "__main__":
    main()
