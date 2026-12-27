#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
anti-citation-directives-check: scans an HTML file for directives that block
citation and snippets, and that sometimes end up on the page without the owner
noticing (inherited from a template, a badly configured SEO plugin, or copied
from another project).

WHAT IT DOES
    Looks in the HTML for:

    1. `<meta name="robots">` (or `googlebot`, `bingbot`) with `nosnippet`,
       `noarchive`, `noimageindex` or `max-snippet:N` (including
       `max-snippet:0`, which removes any quotable passage from the
       traditional search result).
    2. The `data-nosnippet` attribute on any element of the body: it marks a
       specific passage as not quotable even when the rest of the page is
       allowed.
    3. The equivalent HTTP header (`X-Robots-Tag`) when given with `--header`
       (the tool makes no HTTP request; if you have the header, paste it).

    None of these directives prevents indexing: they prevent a passage of the
    page from being shown as a citation (Google snippet, passage cited by an
    AI that respects the directive).

USAGE
    python anti_citation_directives_check.py page.html
    python anti_citation_directives_check.py page.html --header "noindex, max-snippet:0"

LIMITATIONS
    It does not confirm that third-party AI systems respect these directives:
    each provider documents which tags it obeys. The tool reports the presence
    of the directive in the HTML; keeping or removing it is the decision of
    the site owner.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys

DIRETIVAS_ANTI_CITACAO = ("nosnippet", "noarchive", "noimageindex")
META_ROBOTS_RE = re.compile(
    r'(?is)<meta\s+[^>]*name=["\'](robots|googlebot|bingbot)["\'][^>]*content=["\']([^"\']*)["\']'
)
MAX_SNIPPET_RE = re.compile(r"max-snippet:\s*(-?\d+)", re.I)
DATA_NOSNIPPET_RE = re.compile(r"(?is)<[a-z0-9]+[^>]*\bdata-nosnippet\b[^>]*>")


def analisa_content(content: str, origem: str, atencoes: list[str]) -> None:
    partes = [p.strip().lower() for p in content.split(",")]
    for d in DIRETIVAS_ANTI_CITACAO:
        if d in partes:
            atencoes.append(f"{origem}: directive \"{d}\" (blocks citation/snippet of the whole document)")
    m = MAX_SNIPPET_RE.search(content)
    if m:
        valor = int(m.group(1))
        if valor == 0:
            atencoes.append(f"{origem}: \"max-snippet:0\" (removes any quotable passage)")
        elif valor > 0:
            atencoes.append(f"{origem}: \"max-snippet:{valor}\" (limits the quotable passage to {valor} characters)")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Scan HTML for directives that block citation and snippets."
    )
    ap.add_argument("arquivo", metavar="file", help=".html file")
    ap.add_argument("--header", default="",
                     help="value of the X-Robots-Tag HTTP header, if you have it (the tool makes no request)")
    args = ap.parse_args()

    try:
        with open(args.arquivo, encoding="utf-8") as fh:
            html = fh.read()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    atencoes: list[str] = []

    for m in META_ROBOTS_RE.finditer(html):
        nome, content = m.group(1), m.group(2)
        analisa_content(content, f"<meta name=\"{nome}\">", atencoes)

    if args.header:
        analisa_content(args.header, "given X-Robots-Tag header", atencoes)

    data_nosnippet = DATA_NOSNIPPET_RE.findall(html)
    if data_nosnippet:
        atencoes.append(f"{len(data_nosnippet)} element(s) with the data-nosnippet attribute in the body")

    print(f"\n=== anti-citation-directives-check: {args.arquivo} ===")
    if not atencoes:
        print("No anti-citation directive found.")
        sys.exit(0)

    for a in atencoes:
        print("  WARNING  " + a)
    print("\n(Presence of the directive, not confirmation that every AI provider respects it.)")
    sys.exit(1)


if __name__ == "__main__":
    main()
