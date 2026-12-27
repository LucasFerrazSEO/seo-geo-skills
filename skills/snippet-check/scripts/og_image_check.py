#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
og-image-check: checks whether the `og:image` of a URL exists and measures its
real width and height, to know if it meets the recommended minimum (1200px
wide) before the image shows up cropped or pixelated in a share.

WHAT IT DOES
    1. Fetches the URL and extracts the value of `og:image` (and
       `twitter:image` as a fallback, if `og:image` is missing).
    2. Downloads the start of the image and parses the binary header of the
       format (PNG, JPEG, GIF or WEBP) to get the real width and height, with
       no image library (Pillow etc.).
    3. Compares the width with the given minimum (default 1200px).

USAGE
    python og_image_check.py https://example.com/page/
    python og_image_check.py https://example.com/page/ --min-width 1200

LIMITATIONS
    Standard library only (`urllib`), with no JavaScript: if the page builds
    the `og:image` tag in the browser, this script does not see it. Covers
    PNG, JPEG, GIF and WEBP; AVIF dimensions are not parsed.

Author: Lucas Ferraz (lucasferraz.com). No dependency, standard library only.
License: MIT.
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
import urllib.error
import urllib.request

UA = {"User-Agent": "og-image-check/1.0 (+https://github.com/lucasferrazseo/og-image-check)"}
META_RE = re.compile(
    r'(?is)<meta\s+[^>]*(?:property|name)=["\']({prop})["\'][^>]*content=["\']([^"\']+)["\']'
)


def busca_texto(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def busca_bytes(url: str, limite: int = 2_000_000) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read(limite)


def extrai_meta(html: str, prop: str) -> str:
    padrao = re.compile(META_RE.pattern.format(prop=re.escape(prop)), re.I | re.S)
    m = padrao.search(html)
    return m.group(2) if m else ""


def dimensoes_png(dados: bytes) -> tuple[int, int] | None:
    if dados[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    largura, altura = struct.unpack(">II", dados[16:24])
    return largura, altura


def dimensoes_gif(dados: bytes) -> tuple[int, int] | None:
    if dados[:6] not in (b"GIF87a", b"GIF89a"):
        return None
    largura, altura = struct.unpack("<HH", dados[6:10])
    return largura, altura


def dimensoes_jpeg(dados: bytes) -> tuple[int, int] | None:
    if dados[:2] != b"\xff\xd8":
        return None
    i = 2
    tamanho = len(dados)
    while i < tamanho - 1:
        if dados[i] != 0xFF:
            i += 1
            continue
        marcador = dados[i + 1]
        if marcador in (0xD8, 0xD9):
            i += 2
            continue
        if i + 4 > tamanho:
            break
        comprimento_bloco = struct.unpack(">H", dados[i + 2:i + 4])[0]
        if 0xC0 <= marcador <= 0xCF and marcador not in (0xC4, 0xC8, 0xCC):
            if i + 9 > tamanho:
                break
            altura, largura = struct.unpack(">HH", dados[i + 5:i + 9])
            return largura, altura
        i += 2 + comprimento_bloco
    return None


def dimensoes_webp(dados: bytes) -> tuple[int, int] | None:
    if dados[:4] != b"RIFF" or dados[8:12] != b"WEBP":
        return None
    fourcc = dados[12:16]
    if fourcc == b"VP8 ":
        largura, altura = struct.unpack("<HH", dados[26:30])
        return largura & 0x3FFF, altura & 0x3FFF
    if fourcc == b"VP8L":
        b = dados[21:25]
        bits = int.from_bytes(b, "little")
        largura = (bits & 0x3FFF) + 1
        altura = ((bits >> 14) & 0x3FFF) + 1
        return largura, altura
    if fourcc == b"VP8X":
        largura = int.from_bytes(dados[24:27], "little") + 1
        altura = int.from_bytes(dados[27:30], "little") + 1
        return largura, altura
    return None


def dimensoes(dados: bytes) -> tuple[int, int] | None:
    for parser in (dimensoes_png, dimensoes_gif, dimensoes_jpeg, dimensoes_webp):
        resultado = parser(dados)
        if resultado:
            return resultado
    return None


def main() -> None:
    ap = argparse.ArgumentParser(description="Check the existence and dimensions of the og:image of a URL.")
    ap.add_argument("url", help="page URL")
    ap.add_argument("--min-width", "--minimo", dest="minimo", metavar="PX", type=int, default=1200, help="recommended minimum width in px (default 1200)")
    args = ap.parse_args()

    try:
        html = busca_texto(args.url)
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"Failed to fetch {args.url}: {exc}", file=sys.stderr)
        sys.exit(1)

    imagem_url = extrai_meta(html, "og:image") or extrai_meta(html, "twitter:image")
    if not imagem_url:
        print(f"\n=== og-image-check: {args.url} ===\n")
        print("WARNING  no og:image or twitter:image tag found")
        sys.exit(1)

    if imagem_url.startswith("//"):
        imagem_url = "https:" + imagem_url

    print(f"\n=== og-image-check: {args.url} ===\n")
    print(f"Image: {imagem_url}")

    try:
        dados = busca_bytes(imagem_url)
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"WARNING  could not download the image: {exc}")
        sys.exit(1)

    dim = dimensoes(dados)
    if not dim:
        print("WARNING  image downloaded, but could not read the dimensions "
              "(format not supported by this script, or corrupted file)")
        sys.exit(1)

    largura, altura = dim
    print(f"Dimensions: {largura}x{altura}px")
    if largura >= args.minimo:
        print(f"ok  width >= {args.minimo}px")
        sys.exit(0)
    print(f"WARNING  width below the recommended minimum of {args.minimo}px")
    sys.exit(1)


if __name__ == "__main__":
    main()
