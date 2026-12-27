#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
citability-lint: mechanical citability check for text that has to be cut out
and cited by AI search (Google AI Mode/AI Overviews, Gemini, Perplexity,
ChatGPT, Claude).

WHAT IT DOES
    Reads a file (.html, .md or .txt), splits the text into paragraphs and
    applies citability heuristics to each one:

    - paragraph length inside a configurable band (default: 40-170 words; a
      paragraph that is too short is rarely cited alone, one that is too long
      mixes ideas and loses the passage);
    - opening without a vague pronoun (in Portuguese, "isso", "este",
      "ele"...): a paragraph cut out alone loses its referent;
    - numeric data (percentage, thousands, "X mil/milhão") with no source in
      the same paragraph: a citable passage is data + attribution together;
    - filler phrases and clichés of AI-generated content (built-in list in
      Portuguese, extensible with --extra-terms).

    It does not replace human reading or editorial judgment. It is the
    mechanical step that catches what slips through a manual review.

METHOD
    Heuristics written by the author for the review of his own site and
    generalized for public use (no rule specific to a site or CMS). Word
    count by Unicode regex (letters and digits), with no NLP library.

USAGE
    python citability_lint.py article.html
    python citability_lint.py post.md --min-words 40 --max-words 170
    python citability_lint.py text.txt --check-contractions
    python citability_lint.py article.html --extra-terms my-fillers.txt
    python citability_lint.py article.html --strict   # exit code 1 if there is any WARNING

LIMITATIONS
    The word lists cover Brazilian Portuguese only. It does not evaluate the
    truth, depth or originality of the content, only the form of the passage.
    False positives exist: a short definition paragraph or a direct quote may
    be right even outside the band.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field

PRONOMES_VAGOS = (
    "isso", "isto", "este", "esse", "esta", "essa", "estes", "esses",
    "estas", "essas", "ele", "ela", "eles", "elas", "aqui", "tais", "tal",
    "disso", "disto", "desse", "dessa", "deste", "desta", "nesse", "nessa",
    "neste", "nesta",
)

MULETAS = (
    "é importante notar", "é importante lembrar", "é importante destacar",
    "é importante ressaltar", "vale ressaltar", "vale destacar",
    "cabe destacar", "no que diz respeito a", "quando se trata de",
    "em constante evolução", "em constante mudança",
    "cada vez mais presente", "desvende", "descubra o poder",
    "libere o poder", "libere todo o potencial", "mergulhe no mundo",
    "papel crucial", "papel fundamental", "papel essencial", "peça-chave",
    "não é preciso dizer", "nem é preciso dizer", "desnecessário dizer",
    "sem mais delongas", "em resumo", "em conclusão", "no final do dia",
    "no final das contas", "vivemos em uma era", "no mundo digital",
    "hoje em dia", "com o avanço da tecnologia", "solução definitiva",
    "solução perfeita", "revolucionário", "de última geração",
    "game changer", "num mundo cada vez mais", "em um mundo cada vez mais",
)

CONTRACOES = (r"\bnum\b", r"\bnuma\b", r"\bnuns\b", r"\bnumas\b", r"\bpra\b",
              r"\bpro\b", r"\bpros\b", r"\bdum\b", r"\bduma\b", r"\btá\b")

FONTE_MARCADORES = (
    "segundo ", "de acordo com", "fonte", "estudo", "censo", "pesquisa",
    "levantamento", "relatório", "medição", "medido em", "medida em",
    "aponta", "apontam", "registrad", "divulgad", "publicad", "projeç",
)
FONTE_SIGLAS = re.compile(
    r"\b(ibge|fgv|doi|arxiv|zenodo|gartner|semrush|ahrefs|backlinko|"
    r"statista|sebrae|anvisa|receita federal|gsc|search console)\b"
)
NUMERO_ESTATISTICO = re.compile(
    r"\d+(?:[.,]\d+)?\s*%|\b\d{1,3}(?:\.\d{3})+\b|"
    r"\b\d+(?:,\d+)?\s+(?:mil|milhão|milhões|bilhão|bilhões)\b"
)


def conta_palavras(texto: str) -> int:
    return len(re.findall(r"[A-Za-zÀ-ÿ0-9]+", texto))


def strip_tags(html: str) -> str:
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    return re.sub(r"(?s)<[^>]+>", " ", html)


def normaliza(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def primeira_frase(texto: str) -> str:
    texto = normaliza(texto)
    partes = re.split(r"(?<=[.!?])\s", texto, maxsplit=1)
    return partes[0] if partes else texto


def extrai_paragrafos(conteudo: str, formato: str) -> list[str]:
    if formato == "html":
        return [normaliza(strip_tags(p))
                for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", conteudo)]
    # markdown/text: paragraphs separated by a blank line
    blocos = re.split(r"\n\s*\n", conteudo)
    return [normaliza(b) for b in blocos if normaliza(b)]


def detecta_formato(caminho: str) -> str:
    if caminho.lower().endswith((".html", ".htm")):
        return "html"
    return "texto"


@dataclass
class Relatorio:
    ok: list[str] = field(default_factory=list)
    atencao: list[str] = field(default_factory=list)

    def registra_ok(self, msg: str) -> None:
        self.ok.append(msg)

    def registra_atencao(self, msg: str) -> None:
        self.atencao.append(msg)


def linta(paragrafos: list[str], min_w: int, max_w: int,
          checar_contracoes: bool, termos_extra: list[str]) -> Relatorio:
    rel = Relatorio()
    muletas = list(MULETAS) + [t.strip().lower() for t in termos_extra if t.strip()]

    for i, p in enumerate(paragrafos, start=1):
        etiqueta = f"paragraph {i}"
        baixo = p.lower()
        n = conta_palavras(p)

        if n < min_w:
            rel.registra_atencao(f"{etiqueta}: {n} words (below {min_w})")
        elif n > max_w:
            rel.registra_atencao(f"{etiqueta}: {n} words (above {max_w}, consider splitting)")
        else:
            rel.registra_ok(f"{etiqueta}: {n} words (inside the band {min_w}-{max_w})")

        primeira = primeira_frase(p).lower()
        primeira_palavra = primeira.split()[0].strip(",.;:") if primeira.split() else ""
        if primeira_palavra in PRONOMES_VAGOS:
            rel.registra_atencao(f"{etiqueta}: opens with a vague pronoun (\"{primeira_palavra}\"), name the entity")

        achadas = sorted({m for m in muletas if m in baixo})
        if achadas:
            rel.registra_atencao(f"{etiqueta}: filler/cliché found: " + ", ".join(achadas))

        if checar_contracoes:
            hits = sorted({re.sub(r"\\b", "", c) for c in CONTRACOES if re.search(c, baixo)})
            if hits:
                rel.registra_atencao(f"{etiqueta}: colloquial contraction: " + ", ".join(hits))

        limpo = re.sub(r"R\$\s?[\d.,]+", " ", p)
        limpo = re.sub(r"\b(19|20)\d{2}\b", " ", limpo)
        if NUMERO_ESTATISTICO.search(limpo):
            tem_fonte = any(m in baixo for m in FONTE_MARCADORES) or FONTE_SIGLAS.search(baixo)
            if not tem_fonte:
                rel.registra_atencao(f"{etiqueta}: numeric data with no source in the same paragraph")

    return rel


def main() -> None:
    ap = argparse.ArgumentParser(description="Mechanical citability check of a text.")
    ap.add_argument("arquivo", metavar="file", help=".html, .md or .txt file")
    ap.add_argument("--min-words", type=int, default=40, help="minimum words per paragraph (default 40)")
    ap.add_argument("--max-words", type=int, default=170, help="maximum words per paragraph (default 170)")
    ap.add_argument("--check-contractions", "--sem-contracoes", dest="sem_contracoes", action="store_true",
                     help="also check colloquial contractions in pt-BR (num, pra, pro...)")
    ap.add_argument("--extra-terms", "--termos-extra", dest="termos_extra", metavar="FILE", default="",
                     help=".txt file with one extra filler/cliché per line")
    ap.add_argument("--strict", action="store_true",
                     help="exit code 1 if there is any WARNING (default: report only)")
    args = ap.parse_args()

    try:
        with open(args.arquivo, encoding="utf-8") as fh:
            conteudo = fh.read()
    except OSError as exc:
        print(f"Could not read {args.arquivo}: {exc}", file=sys.stderr)
        sys.exit(2)

    termos_extra: list[str] = []
    if args.termos_extra:
        with open(args.termos_extra, encoding="utf-8") as fh:
            termos_extra = fh.readlines()

    formato = detecta_formato(args.arquivo)
    paragrafos = extrai_paragrafos(conteudo, formato)
    if not paragrafos:
        print("No paragraph found in the file.", file=sys.stderr)
        sys.exit(2)

    relatorio = linta(paragrafos, args.min_words, args.max_words,
                       args.sem_contracoes, termos_extra)

    print(f"\n=== citability-lint: {args.arquivo} ===")
    print(f"{len(paragrafos)} paragraph(s) | OK {len(relatorio.ok)} | WARNING {len(relatorio.atencao)}\n")
    for m in relatorio.atencao:
        print("  WARNING  " + m)
    if not relatorio.atencao:
        print("  No warning in the mechanical checks.")
    print("\n(Mechanical check. Human reading and real evidence are still up to you.)")

    sys.exit(1 if (args.strict and relatorio.atencao) else 0)


if __name__ == "__main__":
    main()
