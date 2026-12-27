#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jsonld-graph-check: validates the integrity of a JSON-LD `@graph`: missing or
duplicated `@id`, a reference to a node that does not exist in the graph, and
orphan nodes (no incoming or outgoing link with the rest of the graph). It
also checks the minimum structural parity of `FAQPage`.

WHAT IT DOES
    Reads one or more HTML files (extracts the
    `<script type="application/ld+json">` blocks) or `.json`/`.jsonld` files with the
    JSON-LD itself, and runs five checks on each `@graph` found:

    1. every node has an `@id`;
    2. no `@id` is repeated inside the same graph;
    3. every pure reference (`{"@id": "..."}`) points to a node that exists
       in the graph, or to an explicitly allowed external domain;
    4. a node with no incoming and no outgoing reference is flagged as a
       possible orphan (not an automatic error, it may be intentional);
    5. if there is a `FAQPage`, `hasPart` or `mainEntity` must point to
       `Question` nodes that exist in the graph.

    A fragmented `@graph` (loose nodes not connected to the main entity of
    the page) often shows up in the Google Rich Results Test as disconnected
    cards. This script catches the problem before deploy.

USAGE
    python jsonld_graph_check.py page1.html page2.html
    python jsonld_graph_check.py schema.json
    python jsonld_graph_check.py *.html --allow-external https://example.org --allow-external https://example.net

LIMITATIONS
    Validates structure and referential integrity. It does not validate the
    rich result rules of a specific type (`Product`, `Article`...) or the
    official schema.org vocabulary. For that, use the Google Rich Results
    Test afterwards. An "orphan node" is a warning, not an error: some
    entities (`DefinedTerm`, external glossary) are legitimately
    self-contained.

Author: Lucas Ferraz (lucasferraz.com). No dependencies, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field

BLOCO_JSONLD = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.I | re.S,
)


@dataclass
class Relatorio:
    erros: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)

    def erro(self, msg: str) -> None:
        self.erros.append(msg)

    def aviso(self, msg: str) -> None:
        self.avisos.append(msg)


def extrai_blocos(conteudo: str, eh_json: bool) -> list[dict]:
    if eh_json:
        return [json.loads(conteudo)]
    blocos = []
    for m in BLOCO_JSONLD.findall(conteudo):
        try:
            blocos.append(json.loads(m))
        except json.JSONDecodeError:
            continue
    return blocos


def para_grafo(doc: dict) -> list[dict]:
    if "@graph" in doc:
        return doc["@graph"]
    return [doc]


def coleta_referencias(no: object, refs: set[str]) -> None:
    if isinstance(no, dict):
        if set(no.keys()) == {"@id"}:
            refs.add(no["@id"])
            return
        for valor in no.values():
            coleta_referencias(valor, refs)
    elif isinstance(no, list):
        for item in no:
            coleta_referencias(item, refs)


def checa_grafo(grafo: list[dict], rotulo: str, externos_ok: tuple[str, ...],
                 relatorio: Relatorio) -> None:
    ids: dict[str, dict] = {}
    for no in grafo:
        tipo = no.get("@type", "?")
        oid = no.get("@id")
        if not oid:
            relatorio.erro(f"[{rotulo}] node without @id (type {tipo})")
            continue
        if oid in ids:
            relatorio.erro(f"[{rotulo}] duplicated @id: {oid}")
            continue
        ids[oid] = no

    referencias: set[str] = set()
    coleta_referencias(grafo, referencias)
    for ref in sorted(referencias):
        if ref in ids:
            continue
        if any(ref.startswith(prefixo) for prefixo in externos_ok):
            continue
        relatorio.erro(f"[{rotulo}] dangling reference (points to a node that does not exist): {ref}")

    # incoming/outgoing nodes, to check for orphans
    referenciados_por_outros: set[str] = set()
    for oid, no in ids.items():
        refs_deste_no: set[str] = set()
        coleta_referencias(no, refs_deste_no)
        refs_deste_no.discard(oid)
        for r in refs_deste_no:
            if r in ids:
                referenciados_por_outros.add(r)

    for oid, no in ids.items():
        refs_deste_no: set[str] = set()
        coleta_referencias(no, refs_deste_no)
        refs_deste_no.discard(oid)
        tem_saida = bool(refs_deste_no & set(ids))
        tem_entrada = oid in referenciados_por_outros
        if not tem_saida and not tem_entrada:
            relatorio.aviso(f"[{rotulo}] possible orphan node: {oid} (type {no.get('@type', '?')})")

    for oid, no in ids.items():
        if no.get("@type") != "FAQPage":
            continue
        partes = no.get("hasPart") or no.get("mainEntity") or []
        if isinstance(partes, dict):
            partes = [partes]
        alvos = []
        for p in partes:
            if isinstance(p, dict) and "@id" in p:
                alvos.append(p["@id"])
        if not alvos:
            relatorio.aviso(f"[{rotulo}] FAQPage {oid} has no hasPart/mainEntity pointing to questions")
            continue
        for alvo in alvos:
            alvo_no = ids.get(alvo)
            if alvo_no is None:
                relatorio.erro(f"[{rotulo}] FAQPage {oid} points to a question that does not exist: {alvo}")
            elif alvo_no.get("@type") != "Question":
                relatorio.aviso(f"[{rotulo}] FAQPage {oid} points to a node that is not a Question: {alvo}")

    if not any(rotulo in e for e in relatorio.erros):
        print(f"  ok  {rotulo}: {len(ids)} node(s), {len(referencias)} reference(s)")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Validates the integrity of a JSON-LD @graph (HTML or JSON)."
    )
    ap.add_argument("arquivos", nargs="+", metavar="files", help=".html, .json or .jsonld file(s)")
    ap.add_argument("--allow-external", "--permitir-externo", dest="permitir_externo", metavar="PREFIX", action="append", default=[],
                     help="external URL prefix accepted as a valid reference "
                          "(e.g. https://schema.org). Can be repeated.")
    args = ap.parse_args()

    externos_padrao = ("https://schema.org", "http://schema.org", "https://doi.org")
    externos_ok = externos_padrao + tuple(args.permitir_externo)

    relatorio = Relatorio()
    total_grafos = 0
    for caminho in args.arquivos:
        eh_json = caminho.lower().endswith((".json", ".jsonld"))
        try:
            with open(caminho, encoding="utf-8") as fh:
                conteudo = fh.read()
        except OSError as exc:
            relatorio.erro(f"could not read {caminho}: {exc}")
            continue

        try:
            docs = extrai_blocos(conteudo, eh_json)
        except json.JSONDecodeError as exc:
            relatorio.erro(f"{caminho}: invalid JSON ({exc})")
            continue

        if not docs:
            relatorio.aviso(f"{caminho}: no JSON-LD block found")
            continue

        for i, doc in enumerate(docs):
            rotulo = caminho if len(docs) == 1 else f"{caminho}#{i}"
            checa_grafo(para_grafo(doc), rotulo, externos_ok, relatorio)
            total_grafos += 1

    print(f"\n=== jsonld-graph-check: {total_grafos} graph(s) in {len(args.arquivos)} file(s) ===")
    print(f"ERRORS {len(relatorio.erros)} | WARNINGS {len(relatorio.avisos)}\n")
    for e in relatorio.erros:
        print("  ERROR   " + e)
    for a in relatorio.avisos:
        print("  WARNING " + a)

    sys.exit(1 if relatorio.erros else 0)


if __name__ == "__main__":
    main()
