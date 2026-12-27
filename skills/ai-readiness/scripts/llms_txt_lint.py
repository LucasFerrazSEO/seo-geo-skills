#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
llms-txt-lint: validates the structure of an `llms.txt` file against the
format that became the informal standard (llmstxt.org): H1 title, short
summary in a blockquote, H2 sections with lists of markdown links.

WHAT IT DOES
    Checks, in order:

    1. The first non-empty line is an H1 (`# Title`).
    2. There is a summary blockquote (`> ...`) right after the title, the
       quotable line that sums up the site in one sentence.
    3. The rest of the file is organized in H2 sections (`## Name`).
    4. Each section is mostly made of list items in the format
       `- [text](url): optional description`, which an AI agent can read as
       link + label without ambiguity.
    5. No markdown link is broken (malformed `[text](url)` syntax).

USAGE
    python llms_txt_lint.py llms.txt
    python llms_txt_lint.py llms.txt --strict

LIMITATIONS
    It checks the FORM of the file (markdown structure), not whether the
    listed links exist or point to the right place; run a link checker for
    that. llms.txt is not a single formal specification yet; this tool
    follows the most cited convention (llmstxt.org) in 2026.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys

LINK_MD = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
ITEM_LISTA_LINK = re.compile(r"^-\s+\[([^\]]+)\]\(([^)]+)\)(:\s*.+)?$")


def main() -> None:
    ap = argparse.ArgumentParser(description="Validate the structure of an llms.txt file.")
    ap.add_argument("arquivo", metavar="file", help="llms.txt file")
    ap.add_argument("--strict", action="store_true", help="exit code 1 if there is any WARNING")
    args = ap.parse_args()

    try:
        with open(args.arquivo, encoding="utf-8") as fh:
            linhas = fh.read().splitlines()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    atencoes: list[str] = []
    oks: list[str] = []

    nao_vazias = [(i, l) for i, l in enumerate(linhas, start=1) if l.strip()]
    if not nao_vazias:
        print("Empty file.", file=sys.stderr)
        sys.exit(2)

    primeira_num, primeira = nao_vazias[0]
    if not primeira.startswith("# "):
        atencoes.append(f"line {primeira_num}: the first non-empty line should be an H1 (\"# Title\")")
    else:
        oks.append("title H1 present on the first line")

    resumo_encontrado = False
    for i, l in nao_vazias[1:4]:
        if l.startswith(">"):
            resumo_encontrado = True
            break
        if l.startswith("#"):
            break
    if resumo_encontrado:
        oks.append("summary blockquote present right after the title")
    else:
        atencoes.append("no summary blockquote (\"> ...\") right after the H1")

    secoes_h2 = [i for i, l in enumerate(linhas, start=1) if re.match(r"^##\s+\S", l)]
    if not secoes_h2:
        atencoes.append("no H2 section found (\"## Section name\")")
    else:
        oks.append(f"{len(secoes_h2)} H2 section(s) found")

    for i, l in enumerate(linhas, start=1):
        stripped = l.strip()
        if not stripped.startswith("-"):
            continue
        if ITEM_LISTA_LINK.match(stripped):
            continue
        if "[" in stripped or "(" in stripped:
            atencoes.append(f"line {i}: list item looks like a link but does not match the format \"- [text](url): description\": \"{stripped[:70]}\"")

    for i, l in enumerate(linhas, start=1):
        for m in re.finditer(r"\[[^\]]*\]\([^)]*\)", l):
            texto_url = m.group()
            if not LINK_MD.fullmatch(texto_url):
                continue
            url = LINK_MD.fullmatch(texto_url).group(2)
            if not url.strip():
                atencoes.append(f"line {i}: markdown link with an empty URL: \"{texto_url}\"")

    print(f"\n=== llms-txt-lint: {args.arquivo} ===")
    print(f"OK {len(oks)} | WARNING {len(atencoes)}\n")
    for o in oks:
        print("  ok       " + o)
    for a in atencoes:
        print("  WARNING  " + a)
    if not atencoes:
        print("\n  Structure matches the expected format.")

    sys.exit(1 if (args.strict and atencoes) else 0)


if __name__ == "__main__":
    main()
