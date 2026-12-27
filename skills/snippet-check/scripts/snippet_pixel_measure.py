#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
snippet-pixel-measure: estimates the width in pixels of a title and a meta
description, because Google cuts the snippet by rendered pixel and not by
number of characters (a title full of capital "W" overflows well before 60
characters; a title made of "iiiiii" fits well beyond that).

WHAT IT DOES
    Adds up the advance width of each character in Arial, from the public
    metrics of Helvetica (AFM file of the Adobe Core 14, in units of 1/1000
    em), which Arial reproduces by design. The sum is scaled by the font size
    of each snippet element: title at 20px and meta description at 14px. The
    result is compared with reference limits for desktop and mobile.

USAGE
    python snippet_pixel_measure.py --title "SEO consulting in New York | Example Agency"
    python snippet_pixel_measure.py --meta "Description of the page..."
    python snippet_pixel_measure.py --title "..." --meta "..." --mobile

LIMITATIONS
    The table covers printable ASCII, accented letters (measured as the base
    letter, except the accented "i", wider than "i" in Arial) and common
    typographic punctuation. It ignores kerning and rendering rounding. A
    character outside the table gets a fallback width (1 em for a symbol,
    0.556 em for the rest), because the browser draws it with another font.
    Google can change font and size without notice, and the limits (~600px
    desktop title, ~920px desktop meta) are widely cited approximations, not
    values documented by Google. Use the number as an estimate, not as the
    exact pixel of the cut.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import unicodedata

# Font size Google uses to render each snippet element (Arial).
TAMANHO_TITULO_PX = 20
TAMANHO_META_PX = 14

LIMITES = {
    "titulo_desktop": 600,
    "titulo_mobile": 500,
    "meta_desktop": 920,
    "meta_mobile": 680,
}

# Advance width per character, in units of 1/1000 em.
# Source: Adobe Core 14 AFM, Helvetica.afm (public metrics of Helvetica,
# which Arial reproduces character by character).
LARGURAS = {
    " ": 278, "!": 278, '"': 355, "#": 556, "$": 556, "%": 889, "&": 667,
    "'": 191, "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333,
    ".": 278, "/": 278, ":": 278, ";": 278, "<": 584, "=": 584, ">": 584,
    "?": 556, "@": 1015, "[": 278, "\\": 278, "]": 278, "^": 469, "_": 556,
    "`": 333, "{": 334, "|": 260, "}": 334, "~": 584,
    # typographic punctuation and common signs
    "\u00a0": 278,  # non-breaking space
    "–": 556,  # en dash
    "—": 1000,  # em dash
    "‘": 222, "’": 222, "“": 333, "”": 333,
    "•": 350,  # bullet
    "…": 1000,  # ellipsis
    "«": 556, "»": 556, "·": 278, "°": 400,
    "ª": 370, "º": 365, "©": 737, "®": 737,
    "€": 556, "£": 556, "¿": 611, "¡": 333,
    "×": 584, "÷": 584,
}
LARGURAS.update({d: 556 for d in "0123456789"})
LARGURAS.update(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    (667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833,
     722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611),
))
LARGURAS.update(zip(
    "abcdefghijklmnopqrstuvwxyz",
    (556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833,
     556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500),
))
# In Arial the accented "i" is wider than "i" (278 against 222).
LARGURAS.update({c: 278 for c in "ìíîï"})

# Character outside the table: the browser falls back to another font.
RESERVA_SIMBOLO = 1000  # arrows, emoji and other symbols (category S*)
RESERVA_OUTROS = 556


def largura_caractere(c: str) -> int:
    """Advance width of a character in 1/1000 em."""
    if c in LARGURAS:
        return LARGURAS[c]
    base = unicodedata.normalize("NFD", c)[0]
    if base in LARGURAS:
        return LARGURAS[base]
    categoria = unicodedata.category(c)
    if categoria in ("Mn", "Me", "Cf"):
        return 0  # combining accent or format character, no advance
    if categoria.startswith("S"):
        return RESERVA_SIMBOLO
    return RESERVA_OUTROS


def largura_texto(texto: str, tamanho_px: float) -> float:
    """Estimated width of the text, in pixels, at the given font size."""
    return sum(largura_caractere(c) for c in texto) * tamanho_px / 1000


def avalia(rotulo: str, texto: str, tamanho_px: float, limite: float) -> None:
    largura = largura_texto(texto, tamanho_px)
    n_chars = len(texto)
    pct = largura / limite * 100
    status = "within the limit" if largura <= limite else "PROBABLY CUT"
    print(f"{rotulo}: {n_chars} characters | ~{largura:.0f}px in Arial {tamanho_px:g}px of ~{limite:.0f}px ({pct:.0f}%) | {status}")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Estimate the width in pixels of title and meta description for the SERP."
    )
    ap.add_argument("--title", "--titulo", dest="titulo", metavar="TEXT", default="", help="text of the title")
    ap.add_argument("--meta", metavar="TEXT", default="", help="text of the meta description")
    ap.add_argument("--mobile", action="store_true", help="use the mobile reference limits instead of desktop")
    args = ap.parse_args()

    if not args.titulo and not args.meta:
        ap.error("give --title, --meta, or both")

    sufixo = "mobile" if args.mobile else "desktop"
    print(f"\n=== snippet-pixel-measure ({sufixo}) ===\n")
    if args.titulo:
        avalia("Title", args.titulo, TAMANHO_TITULO_PX, LIMITES[f"titulo_{sufixo}"])
    if args.meta:
        avalia("Meta description", args.meta, TAMANHO_META_PX, LIMITES[f"meta_{sufixo}"])
    print("\n(Estimate from Arial metrics; see LIMITATIONS at the top of the script before treating it as an exact value.)")


if __name__ == "__main__":
    main()
