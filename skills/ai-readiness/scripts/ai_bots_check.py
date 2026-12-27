#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ai-bots-check: checks a robots.txt against the list of known AI bots
(ai_bots.json) and tells, for each bot, whether it is allowed, blocked or has
no explicit rule.

WHAT IT DOES
    Parses the `User-agent:` / `Disallow:` / `Allow:` blocks of a robots.txt
    and, for each bot in the list, works out whether the tested path
    (default: `/`) is blocked, falling back to the `User-agent: *` block when
    the bot has no block of its own.

USAGE
    python ai_bots_check.py robots.txt
    python ai_bots_check.py robots.txt --path /blog/
    python ai_bots_check.py robots.txt --category search
    curl -s https://example.com/robots.txt | python ai_bots_check.py -

LIMITATIONS
    Simple parsing: covers `Disallow`/`Allow` by path prefix and does not
    handle the wildcard (`*`) or the end-of-string `$` the way the full
    protocol does. For a robots.txt with complex rules, check the result by
    hand.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
Code license: MIT. Data license (ai_bots.json): CC BY 4.0.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

# Values of the "categoria" field in ai_bots.json
CATEGORIES = {"search": "busca", "training": "treinamento", "other": "outros"}
def carrega_bots(caminho: str) -> dict:
    with open(caminho, encoding="utf-8") as fh:
        return json.load(fh)


def parseia_robots(texto: str) -> dict[str, dict[str, list[str]]]:
    """Groups User-agent as the protocol says: consecutive User-agent lines
    form one group, valid for all of them until the next User-agent line that
    comes after at least one rule (Disallow/Allow)."""
    blocos: dict[str, dict[str, list[str]]] = {}
    agentes_atuais: list[str] = []
    grupo_com_regra = False
    for linha in texto.splitlines():
        linha = linha.split("#", 1)[0].strip()
        if not linha or ":" not in linha:
            continue
        campo, _, valor = linha.partition(":")
        campo = campo.strip().lower()
        valor = valor.strip()
        if campo == "user-agent":
            if grupo_com_regra:
                agentes_atuais = []
                grupo_com_regra = False
            valor = valor.lower()  # the protocol is case-insensitive for User-agent
            agentes_atuais.append(valor)
            blocos.setdefault(valor, {"disallow": [], "allow": []})
        elif campo == "disallow" and agentes_atuais:
            for a in agentes_atuais:
                if valor:
                    blocos[a]["disallow"].append(valor)
            grupo_com_regra = True
        elif campo == "allow" and agentes_atuais:
            for a in agentes_atuais:
                if valor:
                    blocos[a]["allow"].append(valor)
            grupo_com_regra = True
    return blocos


def bloqueado(regras: dict[str, list[str]], caminho: str) -> bool | None:
    """True = blocked, False = allowed, None = no matching rule."""
    melhor_allow = max((len(p) for p in regras["allow"] if caminho.startswith(p)), default=-1)
    melhor_disallow = max((len(p) for p in regras["disallow"] if caminho.startswith(p)), default=-1)
    if melhor_allow < 0 and melhor_disallow < 0:
        return None
    return melhor_disallow > melhor_allow


def avalia(bot_ua: str, blocos: dict[str, dict[str, list[str]]], caminho: str) -> str:
    if bot_ua.lower() in blocos:
        resultado = bloqueado(blocos[bot_ua.lower()], caminho)
        origem = f"own block ({bot_ua})"
    elif "*" in blocos:
        resultado = bloqueado(blocos["*"], caminho)
        origem = "User-agent: * block"
    else:
        return "no rule (no User-agent: * block and no block of its own)"
    if resultado is True:
        return f"BLOCKED ({origem})"
    if resultado is False:
        return f"allowed ({origem})"
    return f"no rule matching {caminho} ({origem})"


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Check a robots.txt against the list of known AI bots."
    )
    ap.add_argument("robots", help="path of the robots.txt, or '-' to read standard input")
    ap.add_argument("--path", "--caminho", dest="caminho", metavar="PATH", default="/", help="path to test (default: /)")
    ap.add_argument("--category", "--categoria", dest="categoria", default="",
                     choices=[*CATEGORIES, *CATEGORIES.values()], metavar="{search,training,other}",
                     help="filter by category (default: show all)")
    ap.add_argument("--bots-json", default=os.path.join(os.path.dirname(__file__), "ai_bots.json"),
                     help="path of ai_bots.json (default: the one next to the script)")
    args = ap.parse_args()

    dados = carrega_bots(args.bots_json)
    texto = sys.stdin.read() if args.robots == "-" else open(args.robots, encoding="utf-8").read()
    blocos = parseia_robots(texto)

    bots = dados["bots"]
    if args.categoria:
        chosen = CATEGORIES.get(args.categoria, args.categoria)
        bots = [b for b in bots if b["categoria"] == chosen]

    print(f"\n=== ai-bots-check: {args.robots} (tested path: {args.caminho}) ===\n")
    for categoria, rotulo in (("busca", "AI SEARCH"), ("treinamento", "TRAINING AND COLLECTION"),
                              ("outros", "OTHER PURPOSE")):
        do_grupo = [b for b in bots if b["categoria"] == categoria]
        if not do_grupo:
            continue
        print(f"-- {rotulo} --")
        for bot in do_grupo:
            status = avalia(bot["user_agent"], blocos, args.caminho)
            marca = ""
            if bot.get("tipo") == "token":
                marca = " [robots.txt only, never visits]"
            elif bot.get("papel") == "nao_confirmado":
                marca = " [no official page]"
            print(f"  {bot['user_agent']:<24} {bot['produto']:<32} {status}{marca}")
        print()


if __name__ == "__main__":
    main()
