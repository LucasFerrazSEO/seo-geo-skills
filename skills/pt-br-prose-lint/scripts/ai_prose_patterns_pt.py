#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ai-prose-patterns-pt: point out six structural patterns common in AI text, in Portuguese.

Usage:
    python ai_prose_patterns_pt.py file.txt [other.md ...]   # txt, md or html
    python ai_prose_patterns_pt.py --text "passage here"
    cat text.md | python ai_prose_patterns_pt.py             # reads standard input

It is a heuristic with false positives: every warning asks for human review. The exit code
is always 0 (the tool never fails a text, it only warns). Standard library only, Python 3.9+.
"""
import argparse
import html
import re
import sys

PADROES = [
    ("rhetorical question answered at once",
     r"(?:^|[.!?]\s+)([A-ZÀ-Ú][^.?!\n]{0,30}\?)\s+([A-ZÀ-Ú][^.?!\n]{1,45}[.!])", 0),
    ("negative listing",
     r"\bN[ãa]o (?:é|e|são) [^.!?\n]{1,50}[.!]\s+N[ãa]o (?:é|e|são) [^.!?\n]{1,50}[.!]", 0),
    ("analysis gerund at the end of the sentence",
     r",\s+(?:reforçando|destacando|evidenciando|ressaltando|sublinhando|demonstrando|refletindo|consolidando)"
     r"\s+(?:a|o|as|os|que|como)\b[^.!?\n]{0,80}[.!]", re.IGNORECASE),
    ("false range",
     r"\b(?:de|desde) (?:pequen\w+|micro\w*|iniciante\w*|quem está começando)\b[^.,;!?\n]{0,40}"
     r"\b(?:a|até|ao) (?:grand\w+|especialista\w*|quem já)\b", re.IGNORECASE),
    ("self-certified candor",
     r"\b(?:a resposta honesta|sendo bem honest[oa]|sendo honest[oa]|para ser sincer[oa]|a verdade é que)\b",
     re.IGNORECASE),
    ("dramatic fragmentation",
     r"(?:^|(?<=[.!?]))[ \t]*(?:[A-ZÀ-Ú]\w*(?:[ \t]+\w+){0,2}[.!](?:[ \t]+|$)){3,}", 0),
]


def sem_tags(texto):
    texto = re.sub(r"(?is)<(script|style).*?</\1>", " ", texto)
    texto = re.sub(r"(?i)</(h[1-6]|li|summary|dt|th|td|p)>", ".\n", texto)
    return html.unescape(re.sub(r"<[^>]+>", " ", texto))


def analisar(texto):
    if "<" in texto and ">" in texto:
        texto = sem_tags(texto)
    saida = []
    for nome, padrao, flags in PADROES:
        achados = [m.group(0).strip()[:70] for m in re.finditer(padrao, texto, flags | re.MULTILINE)]
        if achados:
            saida.append((nome, len(achados), achados[0]))
    return saida


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("arquivos", metavar="file", nargs="*", help="txt, md or html file(s) (default: standard input)")
    ap.add_argument("--text", "--texto", dest="texto", metavar="TEXT", default=None, help="passage to check")
    a = ap.parse_args()
    entradas = []
    if a.texto is not None:
        entradas.append(("--text", a.texto))
    for f in a.arquivos:
        try:
            with open(f, encoding="utf-8") as fh:
                entradas.append((f, fh.read()))
        except (OSError, UnicodeDecodeError) as e:
            print(f"ERROR {f}: {e}", file=sys.stderr)
            sys.exit(2)
    if not entradas:
        entradas.append(("stdin", sys.stdin.read()))
    for nome, txt in entradas:
        achados = analisar(txt)
        if not achados:
            print(f"OK {nome}: none of the 6 patterns found")
        for n, q, ex in achados:
            print(f"WARNING {nome}: {n} x{q} (e.g. {ex!r})")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    main()
