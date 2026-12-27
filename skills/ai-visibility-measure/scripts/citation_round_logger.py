#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
citation-round-logger: CLI to record "citation rounds": run the same prompt on
several AI assistants (ChatGPT, Claude, Gemini, Perplexity...), note whether
each brand of your comparison set appeared in the answer and in which
position, then compute the share of voice per brand and per assistant.

WHAT IT DOES
    `log`    adds the record of a round (assistant, prompt, date, brands
             mentioned and position of each) to a local JSON file.
    `report` reads the file and computes, per brand and per assistant, in how
             many rounds it appeared and the average position, that is, the
             share of voice.

    It does NOT query any AI by itself: you run the prompt by hand (or with
    another tool/API) in each assistant, read the answer and record here what
    you saw. It is the structured format of the method, not a scraper.

USAGE
    python citation_round_logger.py log --assistant chatgpt --prompt "best running shoes store" \\
        --brand "My Company" --position 2 --brand "Competitor X" --position 1

    python citation_round_logger.py log --assistant perplexity --prompt "best running shoes store" \\
        --brand "My Company" --absent

    python citation_round_logger.py report
    python citation_round_logger.py report --assistant chatgpt
    python citation_round_logger.py --file my-rounds.json report

LIMITATIONS
    Manual record: the quality of the data depends on whoever runs the prompt
    and reads the answer with care. It does not normalize spelling variations
    of a brand between rounds: always use the same exact text for a brand.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

ARQUIVO_PADRAO = "rounds.json"

# Field names of files written before the English version
OLD_KEYS = {"data": "date", "ia": "assistant", "marcas": "brands", "marca": "brand",
            "mencionada": "mentioned", "posicao": "position"}


def _english_keys(value):
    if isinstance(value, list):
        return [_english_keys(v) for v in value]
    if isinstance(value, dict):
        return {OLD_KEYS.get(k, k): _english_keys(v) for k, v in value.items()}
    return value


def carrega(caminho: str) -> list[dict]:
    if not os.path.exists(caminho):
        return []
    with open(caminho, encoding="utf-8") as fh:
        return _english_keys(json.load(fh))


def salva(caminho: str, rodadas: list[dict]) -> None:
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump(rodadas, fh, ensure_ascii=False, indent=2)


def cmd_log(args: argparse.Namespace) -> None:
    rodadas = carrega(args.arquivo)

    posicoes = args.posicao or []
    marcas: list[dict] = []
    if args.ausente:
        if posicoes:
            print("Use --position or --absent, not both.", file=sys.stderr)
            sys.exit(2)
        for nome in args.marca:
            marcas.append({"brand": nome, "mentioned": False, "position": None})
    else:
        if len(args.marca) != len(posicoes):
            print("Each --brand needs a matching --position, in the same order "
                  "(or use --absent if no brand appeared).", file=sys.stderr)
            sys.exit(2)
        for nome, pos in zip(args.marca, posicoes):
            marcas.append({"brand": nome, "mentioned": True, "position": pos})

    registro = {
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "assistant": args.ia,
        "prompt": args.prompt,
        "brands": marcas,
    }
    rodadas.append(registro)
    salva(args.arquivo, rodadas)
    print(f"Round recorded: {args.ia} | \"{args.prompt}\" | {len(marcas)} brand(s) | {args.arquivo}")


def cmd_report(args: argparse.Namespace) -> None:
    rodadas = carrega(args.arquivo)
    if args.ia:
        rodadas = [r for r in rodadas if r["assistant"].lower() == args.ia.lower()]

    if not rodadas:
        print(f"No round found in {args.arquivo}" + (f" for {args.ia}" if args.ia else ""))
        return

    por_marca_ia: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rodadas:
        for m in r["brands"]:
            por_marca_ia[(m["brand"], r["assistant"])].append(m)

    print(f"\n=== citation-round-logger: report ({len(rodadas)} round(s)) ===\n")
    marcas = sorted({m for m, _ in por_marca_ia})
    ias = sorted({i for _, i in por_marca_ia})

    for marca in marcas:
        print(f"-- {marca} --")
        for ia in ias:
            registros = por_marca_ia.get((marca, ia), [])
            if not registros:
                continue
            total = len(registros)
            mencoes = [r for r in registros if r["mentioned"]]
            share = len(mencoes) / total * 100
            posicoes = [r["position"] for r in mencoes if r["position"] is not None]
            pos_media = sum(posicoes) / len(posicoes) if posicoes else None
            linha = f"  {ia:<14} {len(mencoes)}/{total} round(s) ({share:.0f}% share of voice)"
            if pos_media is not None:
                linha += f" | average position {pos_media:.1f}"
            print(linha)
        print()


def main() -> None:
    ap = argparse.ArgumentParser(description="Record and summarize AI citation rounds.")
    ap.add_argument("--file", "--arquivo", dest="arquivo", metavar="FILE", default=ARQUIVO_PADRAO, help=f"JSON file of rounds (default {ARQUIVO_PADRAO})")
    sub = ap.add_subparsers(dest="comando", required=True)

    p_log = sub.add_parser("log", help="record a round")
    p_log.add_argument("--assistant", "--ia", dest="ia", metavar="NAME", required=True, help="AI assistant tested (e.g. chatgpt, claude, gemini, perplexity)")
    p_log.add_argument("--prompt", required=True, help="the exact prompt used")
    p_log.add_argument("--brand", "--marca", dest="marca", metavar="NAME", action="append", required=True, help="name of a brand in the comparison set (repeat per brand)")
    p_log.add_argument("--position", "--posicao", dest="posicao", metavar="N", action="append", type=int, help="position of the brand in the answer (repeat in the same order as --brand)")
    p_log.add_argument("--absent", "--ausente", dest="ausente", action="store_true", help="none of the listed brands appeared in the answer")
    p_log.set_defaults(func=cmd_log)

    p_report = sub.add_parser("report", help="summarize the recorded rounds")
    p_report.add_argument("--assistant", "--ia", dest="ia", metavar="NAME", default="", help="filter by one assistant")
    p_report.set_defaults(func=cmd_report)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
