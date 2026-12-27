#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ai-crawler-log-parser: reads a server log (common/combined format, Apache or
Nginx) and shows how many times each known AI bot hit the site: number of
hits, first and last access, and a sample of the paths visited.

WHAT IT DOES
    Parses lines in the combined log format
    (`IP - - [date] "METHOD path PROTOCOL" status size "referer" "user-agent"`),
    takes the user agent of each line and matches it against the list of
    known AI bots (`ai_bots.json`, same source as the ai-bots-list
    repository). The result is proof of READING (the bot visited the site),
    never proof of citation: whether the AI used the content in an answer
    does not show up in any log.

USAGE
    python ai_crawler_log_parser.py access.log
    python ai_crawler_log_parser.py access.log --category search
    python ai_crawler_log_parser.py access.log --path-contains /blog/
    python ai_crawler_log_parser.py access.log --bots-json other-ai_bots.json
    zcat access.log.gz | python ai_crawler_log_parser.py -

LIMITATIONS
    Covers the standard combined log format (Apache/Nginx). A log in another
    format (structured JSON, CloudFront, Cloudflare Logpush) has to be
    converted first. Bots are detected by substring of the declared user
    agent: a malicious client can forge that header, and this is not an
    IP/ASN verification.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
Code license: MIT. Data license (ai_bots.json): CC BY 4.0.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict

LINHA_LOG = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<data>[^\]]+)\] '
    r'"(?P<metodo>\S+) (?P<caminho>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<tamanho>\S+) '
    r'"(?P<referer>[^"]*)" "(?P<ua>[^"]*)"'
)
# Values of the "categoria" field in ai_bots.json
CATEGORIES = {"search": "busca", "training": "treinamento", "other": "outros"}

def carrega_bots(caminho: str) -> list[dict]:
    with open(caminho, encoding="utf-8") as fh:
        return json.load(fh)["bots"]


def identifica_bot(user_agent: str, bots: list[dict]) -> dict | None:
    ua = user_agent.lower()
    for bot in bots:
        # A robots.txt token (Google-Extended, Applebot-Extended) never visits.
        if bot.get("tipo") != "token" and bot["user_agent"].lower() in ua:
            return bot
    return None


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Classify server log hits by known AI bot."
    )
    ap.add_argument("log", help="log file (combined format), or '-' for standard input")
    ap.add_argument("--category", "--categoria", dest="categoria", default="",
                     choices=[*CATEGORIES, *CATEGORIES.values()], metavar="{search,training,other}",
                     help="filter by category (default: show all)")
    ap.add_argument("--path-contains", "--caminho-contem", dest="caminho_contem", metavar="TEXT", default="",
                     help="only count hits whose path contains this substring (e.g. /blog/)")
    ap.add_argument("--samples", "--amostra", dest="amostra", metavar="N", type=int, default=3,
                     help="how many sample paths to show per bot (default 3)")
    ap.add_argument("--bots-json", default=os.path.join(os.path.dirname(__file__), "ai_bots.json"),
                     help="path of ai_bots.json (default: the one next to the script)")
    args = ap.parse_args()

    bots = carrega_bots(args.bots_json)
    if args.categoria:
        chosen = CATEGORIES.get(args.categoria, args.categoria)
        bots = [b for b in bots if b["categoria"] == chosen]

    contagem: dict[str, int] = defaultdict(int)
    primeiro: dict[str, str] = {}
    ultimo: dict[str, str] = {}
    caminhos: dict[str, list[str]] = defaultdict(list)
    linhas_lidas = 0
    linhas_sem_match = 0

    origem = sys.stdin if args.log == "-" else open(args.log, encoding="utf-8", errors="replace")
    with origem:
        for linha in origem:
            linhas_lidas += 1
            m = LINHA_LOG.search(linha)
            if not m:
                linhas_sem_match += 1
                continue
            if args.caminho_contem and args.caminho_contem not in m.group("caminho"):
                continue
            bot = identifica_bot(m.group("ua"), bots)
            if not bot:
                continue
            ua = bot["user_agent"]
            contagem[ua] += 1
            primeiro.setdefault(ua, m.group("data"))
            ultimo[ua] = m.group("data")
            if len(caminhos[ua]) < args.amostra:
                caminhos[ua].append(m.group("caminho"))

    print(f"\n=== ai-crawler-log-parser: {args.log} ===")
    print(f"{linhas_lidas} line(s) read, {linhas_sem_match} not in the combined log format\n")

    if not contagem:
        print("No known AI bot found in the log.")
        return

    for categoria, rotulo in (("busca", "AI SEARCH"), ("treinamento", "TRAINING AND COLLECTION"),
                              ("outros", "OTHER PURPOSE")):
        do_grupo = [b for b in bots if b["categoria"] == categoria and b["user_agent"] in contagem]
        if not do_grupo:
            continue
        print(f"-- {rotulo} --")
        for bot in sorted(do_grupo, key=lambda b: -contagem[b["user_agent"]]):
            ua = bot["user_agent"]
            print(f"  {ua:<24} {bot['produto']:<32} {contagem[ua]:>6} hit(s)  "
                  f"{primeiro[ua]} -> {ultimo[ua]}")
            for c in caminhos[ua]:
                print(f"      {c}")
        print()

    print("(Proof that the bot read the page, not proof of citation in an AI answer.)")


if __name__ == "__main__":
    main()
