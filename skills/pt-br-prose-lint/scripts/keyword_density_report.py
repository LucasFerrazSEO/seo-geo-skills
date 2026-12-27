#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
keyword-density-report: measures the density and coverage of a keyword in a
Brazilian Portuguese text and lists the most frequent bigrams and trigrams
(without stopwords), to show what the text is really about beyond the keyword
you had in mind.

WHAT IT DOES
    1. Computes the density of the given keyword: occurrences of the exact
       phrase divided by the total of words (for keywords of 1-3 words) or
       word coverage (occurrences x number of words in the keyword, divided
       by the total) for keywords of 4+ words.
    2. Lists the N most frequent bigrams and trigrams of the text, ignoring
       pt-BR stopwords, to show which word combinations dominate the text.

USAGE
    python keyword_density_report.py text.txt --kw "consultoria de seo"
    python keyword_density_report.py text.txt --kw "seo" --top 15
    cat text.txt | python keyword_density_report.py - --kw "seo para ia"

LIMITATIONS
    Keyword density is, at best, a weak sign of relevance: modern search
    engines do not rank by this metric alone. Use it to diagnose mechanical
    repetition (density above 2-3% usually points to forced text), not as a
    target.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter

STOPWORDS_PT = set(
    "a o os as um uma uns umas de do da dos das em no na nos nas por para "
    "com sem que qual quais como quando onde quem e ou seu sua seus suas "
    "mais menos muito pouco sobre entre ser é são está estão foi eram era "
    "tem têm ter deve devem pode podem vai vão isso esse essa este esta "
    "isto aquilo aquele aquela ao aos à às pelo pela pelos pelas num numa "
    "se não sim já ainda muito também até só apenas mas porém".split()
)


def tokeniza(texto: str) -> list[str]:
    return re.findall(r"[a-zà-ÿ0-9]+", texto.lower())


def conta_ngramas(tokens: list[str], n: int) -> Counter:
    ngramas = Counter()
    for i in range(len(tokens) - n + 1):
        grupo = tokens[i:i + n]
        if any(t in STOPWORDS_PT for t in grupo):
            continue
        ngramas[" ".join(grupo)] += 1
    return ngramas


def main() -> None:
    ap = argparse.ArgumentParser(description="Keyword density and most frequent n-grams of a pt-BR text.")
    ap.add_argument("arquivo", metavar="file", help="text file, or '-' for standard input")
    ap.add_argument("--kw", default="", help="keyword to compute the density")
    ap.add_argument("--top", type=int, default=10, help="how many bigrams/trigrams to show (default 10)")
    args = ap.parse_args()

    texto = sys.stdin.read() if args.arquivo == "-" else open(args.arquivo, encoding="utf-8").read()
    tokens = tokeniza(texto)
    total = len(tokens) or 1

    print(f"\n=== keyword-density-report ===")
    print(f"{total} word(s) in the text\n")

    if args.kw:
        kw = args.kw.lower().strip()
        kw_palavras = kw.split()
        baixo = texto.lower()
        if len(kw_palavras) >= 4:
            ocorrencias = len(re.findall(re.escape(kw), baixo))
            densidade = ocorrencias * len(kw_palavras) / total * 100
            metodo = "word coverage (keyword of 4+ words)"
        else:
            ocorrencias = len(re.findall(re.escape(kw), baixo))
            densidade = ocorrencias / total * 100
            metodo = "exact phrase"
        alerta = ", above 2%, consider reducing repetition" if densidade > 2 else ""
        print(f"Keyword \"{args.kw}\" ({metodo}): {ocorrencias} occurrence(s), density {densidade:.2f}%{alerta}\n")

    for n, rotulo in ((2, "bigrams"), (3, "trigrams")):
        contagem = conta_ngramas(tokens, n)
        mais_comuns = contagem.most_common(args.top)
        print(f"-- Most frequent {rotulo} --")
        if not mais_comuns:
            print("  (none, text too short)")
        for termo, freq in mais_comuns:
            print(f"  {freq:>4}x  {termo}")
        print()


if __name__ == "__main__":
    main()
