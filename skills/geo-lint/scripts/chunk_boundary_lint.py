#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
chunk-boundary-lint: checks whether the first paragraph of each section (H2/H3)
of an HTML file survives alone when an AI search system cuts out only that
section, away from the context of the whole page.

WHAT IT DOES
    Splits the HTML by H2/H3 headings and, for the first paragraph of each
    section, checks two things:

    1. **Chunk boundary.** The paragraph must not open with a connective that
       depends on what came before (in Portuguese, "além disso", "por isso",
       "também", "no entanto"...): if the section is cut out alone, that
       connective has no referent.
    2. **Answer-first.** The paragraph should repeat at least one term of its
       own heading, the sign that the section answers its own question/topic
       in the first sentence, without making the reader (or the retrieval
       system) infer it from the rest of the text.

    It is the sibling of citability-lint (which audits the isolated
    paragraph); this one audits the section boundary.

USAGE
    python chunk_boundary_lint.py article.html
    python chunk_boundary_lint.py article.html --strict

LIMITATIONS
    The connective list covers Brazilian Portuguese only, and the input must
    be HTML with H2/H3 (not markdown). "Answer-first" is a word stem
    heuristic (6 characters), not a semantic synonym: it can give a false
    positive when the section uses a different but related term.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys

CONECTIVOS_DEPENDENTES = (
    "além disso", "por isso", "também ", "no entanto", "mas ", "e ",
    "já ", "outro ", "outra ", "assim,", "desse modo", "dessa forma",
    "com isso", "apesar disso", "mesmo assim", "ainda assim", "portanto",
    "logo,", "então ",
)

STOPWORDS_HEADING = set(
    "o a os as um uma umas uns de do da dos das em no na nos nas por para "
    "com sem que qual quais como quando onde quem e ou seu sua seus suas "
    "mais menos muito sobre entre ser é são está estão tem têm deve devem "
    "pode podem vai vão foi hoje ainda cada todo toda pela pelo pelas "
    "pelos meu minha nem não sim isso esse essa este esta".split()
)


def strip_tags(html: str) -> str:
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    return re.sub(r"(?s)<[^>]+>", " ", html)


def normaliza(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def extrai_secoes(html: str) -> list[tuple[str, str]]:
    partes = re.split(r"(?is)(<h[23][^>]*>.*?</h[23]>)", html)
    secoes = []
    i = 1
    while i < len(partes):
        heading = normaliza(strip_tags(partes[i]))
        corpo = partes[i + 1] if i + 1 < len(partes) else ""
        secoes.append((heading, corpo))
        i += 2
    return secoes


def primeiro_paragrafo(corpo: str) -> str:
    m = re.search(r"(?is)<p[^>]*>(.*?)</p>", corpo)
    return normaliza(strip_tags(m.group(1))) if m else ""


def termos_significativos(texto: str) -> set[str]:
    palavras = re.findall(r"[a-zà-ÿ0-9]+", texto.lower())
    return {p[:6] for p in palavras if p not in STOPWORDS_HEADING and len(p) >= 3}


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Check whether the 1st paragraph of each HTML section survives out of context."
    )
    ap.add_argument("arquivo", metavar="file", help=".html file")
    ap.add_argument("--strict", action="store_true", help="exit code 1 if there is any WARNING")
    args = ap.parse_args()

    try:
        with open(args.arquivo, encoding="utf-8") as fh:
            html = fh.read()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    secoes = extrai_secoes(html)
    if not secoes:
        print("No H2/H3 section found in the file.", file=sys.stderr)
        sys.exit(2)

    atencoes: list[str] = []
    oks: list[str] = []
    for heading, corpo in secoes:
        p1 = primeiro_paragrafo(corpo)
        if not p1:
            atencoes.append(f"\"{heading[:50]}\": section with no paragraph (only list/table/image?)")
            continue
        p1_baixo = p1.lower()
        aberto_com_conectivo = next((c for c in CONECTIVOS_DEPENDENTES if p1_baixo.startswith(c)), None)
        if aberto_com_conectivo:
            atencoes.append(
                f"\"{heading[:50]}\": 1st paragraph opens with the connective \"{aberto_com_conectivo.strip()}\" "
                "(the section does not survive alone, out of context)"
            )

        termos_head = termos_significativos(heading)
        termos_par = termos_significativos(p1)
        if termos_head and not (termos_head & termos_par):
            atencoes.append(f"\"{heading[:50]}\": 1st paragraph repeats no term of the heading (answer-first)")

        if not aberto_com_conectivo and (not termos_head or (termos_head & termos_par)):
            oks.append(heading)

    print(f"\n=== chunk-boundary-lint: {args.arquivo} ===")
    print(f"{len(secoes)} section(s) | OK {len(oks)} | WARNING {len(atencoes)}\n")
    for a in atencoes:
        print("  WARNING  " + a)
    if not atencoes:
        print("  No warning in the mechanical checks.")
    print("\n(Mechanical check of the chunk boundary. Human reading is still needed.)")

    sys.exit(1 if (args.strict and atencoes) else 0)


if __name__ == "__main__":
    main()
