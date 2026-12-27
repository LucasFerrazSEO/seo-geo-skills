#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
heading-structure-lint: checks the heading hierarchy (H1-H6) of an HTML file:
skipped level (H2 straight to H4, with no H3), more than one H1 on the page (or
none, when one is expected) and empty headings.

WHAT IT DOES
    Walks through the headings in document order and checks:

    1. **Skipped level.** An H2 must not jump straight to an H4 without an H3:
       it breaks the tree a screen reader or an indexing system uses to
       understand how the content is organized.
    2. **Single H1.** By default it expects exactly one H1 on the page (the
       most common model of semantic HTML5). Adjustable for pages that have no
       H1 on purpose (content fragment, glossary embedded in another template).
    3. **Empty heading.** A heading with no text (only spaces, or only a
       decorative tag inside) serves neither navigation nor citation.

USAGE
    python heading_structure_lint.py page.html
    python heading_structure_lint.py fragment.html --no-h1
    python heading_structure_lint.py page.html --strict

LIMITATIONS
    Only the order of headings in the HTML, not the rendered visual order (CSS
    that reorders visually is not detected). It does not judge whether the
    text of the heading is good, only the structure.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys

HEADING_RE = re.compile(r"(?is)<h([1-6])[^>]*>(.*?)</h\1>")


def strip_tags(html: str) -> str:
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    return re.sub(r"(?s)<[^>]+>", " ", html)


def normaliza(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def main() -> None:
    ap = argparse.ArgumentParser(description="Check the heading hierarchy of an HTML file.")
    ap.add_argument("arquivo", metavar="file", help=".html file")
    ap.add_argument("--no-h1", "--sem-h1", dest="sem_h1", action="store_true",
                     help="the page must not have an H1 (fragment/embedded glossary)")
    ap.add_argument("--strict", action="store_true", help="exit code 1 if there is any WARNING")
    args = ap.parse_args()

    try:
        with open(args.arquivo, encoding="utf-8") as fh:
            html = fh.read()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    headings = [(int(m.group(1)), normaliza(strip_tags(m.group(2)))) for m in HEADING_RE.finditer(html)]
    if not headings:
        print("No heading found in the file.", file=sys.stderr)
        sys.exit(2)

    atencoes: list[str] = []

    n_h1 = sum(1 for nivel, _ in headings if nivel == 1)
    if args.sem_h1:
        if n_h1:
            atencoes.append(f"{n_h1} H1 found, but --no-h1 asks for zero")
    elif n_h1 == 0:
        atencoes.append("no H1 on the page (exactly 1 expected)")
    elif n_h1 > 1:
        atencoes.append(f"{n_h1} H1 found (exactly 1 expected)")

    nivel_anterior = headings[0][0]
    for nivel, texto in headings:
        if not texto:
            atencoes.append(f"heading H{nivel} empty (no text)")
        if nivel - nivel_anterior > 1:
            atencoes.append(
                f"skipped level: H{nivel_anterior} -> H{nivel} "
                f"(\"{texto[:50]}\") with no heading in between"
            )
        nivel_anterior = nivel

    print(f"\n=== heading-structure-lint: {args.arquivo} ===")
    print(f"{len(headings)} heading(s) | WARNING {len(atencoes)}\n")
    for h_nivel, h_texto in headings:
        print(f"  H{h_nivel}  {h_texto[:70]}")
    print()
    for a in atencoes:
        print("  WARNING  " + a)
    if not atencoes:
        print("  No warning in the hierarchy.")

    sys.exit(1 if (args.strict and atencoes) else 0)


if __name__ == "__main__":
    main()
