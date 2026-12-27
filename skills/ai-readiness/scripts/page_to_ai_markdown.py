#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
page-to-ai-markdown: extracts what is left of a page after removing menu,
footer, form and other interface elements, and shows the result as clean
markdown: an approximation of what an AI search crawler (GPTBot, ClaudeBot,
PerplexityBot and similar) can read when the initial HTML is already rendered
on the server.

WHAT IT DOES
    Fetches a URL, removes script/style/nav/header/footer/form/aside and
    common noise blocks (menu, cookie, sidebar, social networks,
    testimonials), and converts the rest to markdown. Saves a file with
    frontmatter (title, meta description, word count) or prints to the
    terminal.

    It does not run JavaScript. If the page depends on client-side rendering
    (SPA with no SSR), the result shows exactly that problem: little or no
    text left, the same void a crawler that does not run JS would see.

METHOD
    The removed classes/ids are generic interface patterns (menu, cookie,
    sidebar, sharing), with no rule specific to any site. The content goes to
    a file, not to the context of an AI session.

USAGE
    python page_to_ai_markdown.py https://example.com/page/
    python page_to_ai_markdown.py https://example.com/page/ --out page.md
    python page_to_ai_markdown.py https://example.com/page/ --stdout
    python page_to_ai_markdown.py https://example.com/page/ --cache-bust

LIMITATIONS
    Plain HTML with no JavaScript, on purpose: that is the point of the tool.
    Noise removal is heuristic (common classes/ids); on an unusual page some
    noise may stay or real content may be cut.

Author: Lucas Ferraz (lucasferraz.com).
Dependencies: requests, beautifulsoup4, markdownify (see requirements.txt).
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

try:
    import requests
    from bs4 import BeautifulSoup
    from markdownify import markdownify as to_markdown
except ImportError:
    print(
        "Missing dependency. Install with:\n"
        "    pip install -r requirements.txt",
        file=sys.stderr,
    )
    sys.exit(2)

UA = {"User-Agent": "page-to-ai-markdown/1.0 (+https://github.com/lucasferrazseo/page-to-ai-markdown)"}

TAGS_DESCARTADAS = ["script", "style", "noscript", "header", "footer", "nav", "form", "aside"]
CLASSES_RUIDO = re.compile(
    r"(menu|breadcrumb|cookie|offcanvas|sidebar|widget|site-header|"
    r"site-footer|related|cta|whatsapp|social|share|depoiment|review|"
    r"testimonial|avaliac|estrela)",
    re.I,
)


def escolhe_parser() -> str:
    for parser in ("lxml", "html.parser"):
        try:
            BeautifulSoup("<i></i>", parser)
            return parser
        except Exception:  # noqa: BLE001
            continue
    return "html.parser"


def com_cache_bust(url: str, ativo: bool) -> str:
    if not ativo:
        return url
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}v={int(time.time())}"


def slugifica(texto: str) -> str:
    texto = texto.strip().lower()
    trocas = [("á", "a"), ("à", "a"), ("â", "a"), ("ã", "a"), ("é", "e"),
              ("ê", "e"), ("í", "i"), ("ó", "o"), ("ô", "o"), ("õ", "o"),
              ("ú", "u"), ("ç", "c")]
    for a, b in trocas:
        texto = texto.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", texto).strip("-") or "page"


def nome_arquivo(url: str) -> str:
    partes = urlparse(url)
    segmentos = [s for s in partes.path.split("/") if s]
    base = segmentos[-1] if segmentos else partes.netloc.replace(".", "-")
    return slugifica(base) + ".md"


def limpa(soup: "BeautifulSoup") -> "BeautifulSoup":
    for tag in soup(TAGS_DESCARTADAS):
        tag.decompose()
    for el in soup.find_all(attrs={"class": CLASSES_RUIDO}):
        el.decompose()
    for el in soup.find_all(attrs={"id": CLASSES_RUIDO}):
        el.decompose()
    return soup.body or soup


def meta(soup: "BeautifulSoup", *seletores: dict) -> str:
    for sel in seletores:
        tag = soup.find("meta", attrs=sel)
        if tag and tag.get("content"):
            return tag["content"].strip()
    return ""


def decode_html(raw: bytes, content_type: str = "") -> str:
    """Page bytes to text. Uses the charset of the HTTP header, then the one in the
    first 2048 bytes of the HTML. With none, or with Latin-1 (often a server default
    that is wrong), tries UTF-8 and falls back to Windows-1252."""
    m = re.search(r"charset\s*=\s*[\"']?([\w.:-]+)", content_type or "", re.I)
    if m:
        name = m.group(1).lower()
    else:
        m = re.search(rb"<meta[^>]+charset\s*=\s*[\"']?([\w.:-]+)", raw[:2048], re.I)
        name = m.group(1).decode("ascii", "replace").lower() if m else ""
    if name and name not in ("iso-8859-1", "latin1", "latin-1", "windows-1252", "cp1252", "us-ascii"):
        try:
            return raw.decode(name, "replace").lstrip("\ufeff")
        except LookupError:
            pass
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def extrai(url: str, cache_bust: bool) -> tuple[str, str, str, int]:
    resposta = requests.get(com_cache_bust(url, cache_bust), headers=UA, timeout=30)
    resposta.raise_for_status()
    soup = BeautifulSoup(decode_html(resposta.content, resposta.headers.get("Content-Type", "")),
                         escolhe_parser())
    titulo = (soup.title.string if soup.title else "").strip()
    descricao = meta(soup, {"name": "description"}, {"property": "og:description"})
    corpo = limpa(soup)
    md = to_markdown(str(corpo), heading_style="ATX")
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    palavras = len(md.split())
    return md, titulo, descricao, palavras


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Extract what is left of a page after removing the interface, as clean markdown."
    )
    ap.add_argument("url", help="page URL")
    ap.add_argument("--out", default="", help="output file (default: name derived from the URL)")
    ap.add_argument("--stdout", action="store_true", help="print the markdown to the terminal instead of saving it")
    ap.add_argument("--cache-bust", action="store_true", help="add ?v=timestamp to the URL before fetching")
    args = ap.parse_args()

    try:
        md, titulo, descricao, palavras = extrai(args.url, args.cache_bust)
    except requests.RequestException as exc:
        print(f"Failed to fetch {args.url}: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.stdout:
        print(md)
        print(f"\n--- {palavras} word(s) left ---", file=sys.stderr)
        return

    caminho = args.out or nome_arquivo(args.url)
    frontmatter = (
        "---\n"
        f"url: {args.url}\n"
        f"title: {titulo!r}\n"
        f"meta_description: {descricao!r}\n"
        f"fetched_at: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n"
        f"words: {palavras}\n"
        "---\n\n"
    )
    with open(caminho, "w", encoding="utf-8") as fh:
        fh.write(frontmatter + md)
    print(f"{caminho} | {titulo} | {palavras} words left")


if __name__ == "__main__":
    main()
