#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
internal-link-audit: internal link audit through a polite crawl of a single
host, with editorial rules on top of the technical ones.

WHAT IT DOES
    Crawls a site from a start URL or a sitemap, same host only, and builds
    the internal link graph (from the whole page or, with --body-only, only
    from the main content, without nav/header/footer/aside). Then it reports:

    - orphan pages: they are in the sitemap and no crawled page links to them
      (requires --sitemap);
    - pages with few incoming links (--min-inlinks, default 2) and click depth
      above --max-depth (default 3) from the start page;
    - the same URL linked 2 or more times in the same body text (editorial
      rule "one URL, one link per text");
    - generic anchor ("click here", "learn more", "read more"...), the same
      exact anchor pointing to different URLs (anchor conflict) and URLs that
      receive many different anchors (a list, for review);
    - internal link with rel=nofollow;
    - internal link that redirects (3xx) or is broken (4xx/5xx), with the
      status checked by a polite HEAD request;
    - internal link with a tracking parameter (utm_ and similar).

METHOD
    Born from internal rules of lucasferrazseo.com: one URL, one link per
    text; no internal nofollow; broken links go into the compliance batch.
    Generalized for public use, with no site-specific or CMS-specific rule.
    Breadth-first crawl (BFS) that respects robots.txt, with an identifiable
    User-Agent, a delay between requests and a URL limit.

USAGE
    python internal_link_audit.py https://example.com/
    python internal_link_audit.py https://example.com/ --sitemap https://example.com/sitemap.xml
    python internal_link_audit.py --sitemap https://example.com/sitemap.xml --body-only
    python internal_link_audit.py https://example.com/ --max-urls 100 --delay 2
    python internal_link_audit.py https://example.com/ --csv edges.csv --json report.json
    python internal_link_audit.py https://example.com/ --strict   # exit code 1 on any WARNING/FAIL

LIMITATIONS
    Does not run JavaScript: links created in the browser are not in the
    graph. Main content detection is heuristic (main, article, role=main,
    common content classes). With a low --max-urls, part of the site is left
    out, incoming links are undercounted and the orphan list is unreliable.
    Nothing here guarantees a Google position or a citation by AI.

Author: Lucas Ferraz (lucasferraz.com). Dependencies: requests, beautifulsoup4, lxml
(see requirements.txt).
License: MIT.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
import zlib
from collections import defaultdict, deque
from urllib.parse import parse_qsl, urldefrag, urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover
    print("Missing dependencies. Run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(2)

NOME = "internal-link-audit"
UA = f"{NOME}/1.0 (+https://github.com/LucasFerrazSEO/{NOME})"

ANCORAS_GENERICAS = {
    "clique aqui", "saiba mais", "leia mais", "aqui", "veja mais", "confira",
    "acesse", "clique", "mais", "ver mais", "continue lendo", "leia o artigo",
    "click here", "read more", "learn more", "here", "more", "this", "link",
    "continue reading", "see more",
}
PARAMS_RASTREIO = re.compile(
    r"^(utm_[a-z]+|fbclid|gclid|gbraid|wbraid|msclkid|dclid|igshid|mc_cid|mc_eid|_hsenc|_hsmi|yclid)$", re.I)
EXT_NAO_HTML = re.compile(
    r"\.(jpe?g|png|gif|webp|avif|svg|ico|pdf|zip|rar|gz|mp4|mp3|webm|css|js|json|xml|txt|docx?|xlsx?|pptx?|woff2?|ttf)$",
    re.I)
SELETORES_CORPO = ("main", "article", "[role=main]", ".entry-content", ".post-content",
                   ".article-content", "#content", ".content")
REMOVER_NO_CORPO = ("nav", "header", "footer", "aside", "[role=navigation]", "[role=banner]",
                    "[role=contentinfo]", "[role=complementary]", "script", "style", "noscript", "template")


# --------------------------------------------------------------------------- network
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


class Rede:
    def __init__(self, delay: float, timeout: float):
        self.delay = max(0.0, delay)
        self.timeout = timeout
        self.sessao = requests.Session()
        self.sessao.headers.update({"User-Agent": UA})
        self._ultima = 0.0
        self.requisicoes = 0
        self.eventos_429: list[str] = []

    def pede(self, metodo: str, url: str, **kw) -> requests.Response:
        kw.setdefault("timeout", self.timeout)
        for tentativa in range(2):
            falta = self.delay - (time.monotonic() - self._ultima)
            if falta > 0:
                time.sleep(falta)
            self._ultima = time.monotonic()
            self.requisicoes += 1
            resp = self.sessao.request(metodo, url, **kw)
            if resp.status_code == 429:
                if tentativa == 0:
                    espera = resp.headers.get("Retry-After", "")
                    time.sleep(min(max(int(espera) if espera.isdigit() else 10, 1), 60))
                    continue
                self.eventos_429.append(url)
            return resp
        return resp


# ------------------------------------------------------------------ URLs
def host_de(url: str) -> str:
    h = (urlparse(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def normaliza(url: str, barra: str) -> str:
    url, _ = urldefrag(url.strip())
    p = urlparse(url)
    esquema = p.scheme.lower()
    host = (p.hostname or "").lower()
    porta = p.port
    netloc = host if not porta or (esquema, porta) in (("http", 80), ("https", 443)) else f"{host}:{porta}"
    caminho = p.path or "/"
    ultimo = caminho.rsplit("/", 1)[-1]
    if caminho != "/" and "." not in ultimo:
        if barra == "add" and not caminho.endswith("/"):
            caminho += "/"
        elif barra == "remove":
            caminho = caminho.rstrip("/") or "/"
    return urlunparse((esquema, netloc, caminho, "", p.query, ""))


def tem_rastreio(url: str) -> list[str]:
    return [k for k, _ in parse_qsl(urlparse(url).query, keep_blank_values=True) if PARAMS_RASTREIO.match(k)]


def texto_ancora(a) -> str:
    texto = " ".join(a.get_text(" ", strip=True).split())
    if texto:
        return texto
    img = a.find("img", alt=True)
    if img and img.get("alt", "").strip():
        return f"[img] {img['alt'].strip()}"
    for attr in ("aria-label", "title"):
        if a.get(attr, "").strip():
            return f"[{attr}] {a[attr].strip()}"
    return "(no text)"


def chave_ancora(texto: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", texto.casefold()).split())


# ------------------------------------------------------------------ HTML
def escolhe_parser() -> str:
    try:
        BeautifulSoup("<i></i>", "lxml")
        return "lxml"
    except Exception:  # noqa: BLE001
        return "html.parser"


PARSER = escolhe_parser()


def conteudo_principal(soup: BeautifulSoup):
    """Copy of the main content without nav/header/footer/aside."""
    copia = BeautifulSoup(str(soup), PARSER)
    for sel in REMOVER_NO_CORPO:
        for el in copia.select(sel):
            el.decompose()
    for sel in SELETORES_CORPO:
        el = copia.select_one(sel)
        if el and el.find("a"):
            return el
    return copia.body or copia


def links_de(raiz, base: str, barra: str) -> list[dict]:
    saida = []
    for a in raiz.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:", "sms:", "whatsapp:")):
            continue
        try:
            absoluto = urljoin(base, href)
            destino = normaliza(absoluto, barra)
        except ValueError:
            continue  # malformed URL, such as an invalid port
        if urlparse(absoluto).scheme not in ("http", "https"):
            continue
        if urlparse(absoluto).path.startswith("/cdn-cgi/"):
            continue  # Cloudflare e-mail obfuscation and utilities, not pages
        rel = a.get("rel") or []
        rel = rel if isinstance(rel, list) else str(rel).split()
        saida.append({
            "href": absoluto, "destino": destino, "ancora": texto_ancora(a),
            "nofollow": "nofollow" in [r.lower() for r in rel],
        })
    return saida


# ------------------------------------------------------------------ sitemap
def le_sitemap(url: str, rede: Rede, limite: int, profundidade: int = 0) -> tuple[list[str], list[str]]:
    urls, erros = [], []
    try:
        resp = rede.pede("GET", url)
    except requests.RequestException as exc:
        return urls, [f"sitemap {url}: {exc.__class__.__name__}"]
    if resp.status_code != 200:
        return urls, [f"sitemap {url}: HTTP {resp.status_code}"]
    try:
        dados = resp.content
        raiz = ET.fromstring(gzip.decompress(dados) if dados[:2] == b"\x1f\x8b" else dados)
    except requests.RequestException as exc:
        return urls, [f"sitemap {url}: {exc.__class__.__name__}"]
    except (OSError, EOFError, zlib.error) as exc:
        return urls, [f"sitemap {url}: invalid gzip data ({exc})"]
    except ET.ParseError as exc:
        return urls, [f"sitemap {url}: invalid XML ({exc})"]
    # Only the <loc> of each entry: an <image:loc> is one level below and is not a page.
    locs = [el.text.strip() for entrada in raiz for el in entrada
            if isinstance(el.tag, str) and el.tag.rsplit("}", 1)[-1] == "loc" and el.text]
    if raiz.tag.endswith("sitemapindex"):
        if profundidade >= 2:
            return urls, [f"sitemap {url}: index nested too deep, ignored"]
        for filho in locs:
            if len(urls) >= limite:
                break
            u, e = le_sitemap(filho, rede, limite - len(urls), profundidade + 1)
            urls += u
            erros += e
    else:
        urls = locs[:limite]
    return urls, erros


# ------------------------------------------------------------------ crawl
def audita(args) -> dict:
    rede = Rede(args.delay, args.timeout)
    barra = args.barra_final
    erros_gerais: list[str] = []

    sitemap_urls: list[str] = []
    if args.sitemap:
        brutas, erros = le_sitemap(args.sitemap, rede, 50000)
        erros_gerais += erros
        for u in dict.fromkeys(brutas):
            try:
                sitemap_urls.append(normaliza(u, barra))
            except ValueError:
                erros_gerais.append(f"sitemap {args.sitemap}: malformed URL ({u})")
        sitemap_urls = list(dict.fromkeys(sitemap_urls))

    inicio = args.url or (f"{urlparse(args.sitemap).scheme}://{urlparse(args.sitemap).netloc}/")
    inicio = normaliza(inicio, barra)
    host = host_de(inicio)

    robots = RobotFileParser()
    robots_url = f"{urlparse(inicio).scheme}://{urlparse(inicio).netloc}/robots.txt"
    try:
        r = rede.pede("GET", robots_url)
        robots.parse(r.text.splitlines() if r.status_code == 200 else [])
    except requests.RequestException:
        robots.parse([])

    interno = lambda u: host_de(u) == host  # noqa: E731

    fila = deque([(inicio, 0)])
    profundidade = {inicio: 0}
    paginas: dict[str, dict] = {}   # requested URL -> data
    status: dict[str, int | str] = {}
    redireciona_para: dict[str, str] = {}
    bloqueadas_robots: list[str] = []
    arestas: list[dict] = []
    sitemap_pendentes = deque(u for u in sitemap_urls if interno(u))

    while len(paginas) < args.max_urls and (fila or sitemap_pendentes):
        if fila:
            url, prof = fila.popleft()
        else:
            url = sitemap_pendentes.popleft()
            if url in paginas:
                continue
            prof = None
        if url in paginas:
            continue
        if EXT_NAO_HTML.search(urlparse(url).path):
            continue
        if not robots.can_fetch(UA, url):
            bloqueadas_robots.append(url)
            paginas[url] = {"url": url, "status": "robots", "depth": prof, "html": False}
            continue
        try:
            resp = rede.pede("GET", url, allow_redirects=True, stream=True)
        except requests.RequestException as exc:
            status[url] = exc.__class__.__name__
            paginas[url] = {"url": url, "status": status[url], "depth": prof, "html": False}
            continue
        primeiro = resp.history[0].status_code if resp.history else resp.status_code
        status[url] = primeiro
        final = normaliza(resp.url, barra)
        if resp.history and final != url:
            redireciona_para[url] = final
        tipo = resp.headers.get("Content-Type", "")
        pag = {"url": url, "status": primeiro, "final_status": resp.status_code, "final": final,
               "depth": prof, "html": False, "body_links": 0, "total_links": 0}
        paginas[url] = pag
        if resp.status_code != 200 or "html" not in tipo.lower() or not interno(final):
            resp.close()
            continue
        try:
            html = decode_html(resp.content, tipo)
        except requests.RequestException as exc:  # the connection dropped in the middle of the page
            status[url] = pag["status"] = exc.__class__.__name__
            continue
        pag["html"] = True
        soup = BeautifulSoup(html, PARSER)
        base_tag = soup.find("base", href=True)
        base = urljoin(resp.url, base_tag["href"]) if base_tag else resp.url
        canonical = soup.find("link", rel=lambda v: v and "canonical" in (v if isinstance(v, list) else [v]))
        pag["canonical"] = canonical.get("href", "") if canonical else ""
        todos = links_de(soup, base, barra)
        corpo = links_de(conteudo_principal(soup), base, barra)
        chaves_corpo = defaultdict(int)
        for l in corpo:
            chaves_corpo[(l["destino"], l["ancora"])] += 1
        usados = corpo if args.body_only else todos
        restante = dict(chaves_corpo)
        for l in usados:
            if not interno(l["destino"]):
                continue
            k = (l["destino"], l["ancora"])
            no_corpo = restante.get(k, 0) > 0
            if no_corpo:
                restante[k] -= 1
            arestas.append({"source": final, "target": l["destino"], "anchor": l["ancora"],
                            "nofollow": l["nofollow"], "in_body": no_corpo, "href": l["href"]})
            if l["destino"] not in profundidade and prof is not None:
                profundidade[l["destino"]] = prof + 1
                fila.append((l["destino"], prof + 1))
        pag["total_links"] = sum(1 for l in todos if interno(l["destino"]))
        pag["body_links"] = sum(1 for l in corpo if interno(l["destino"]))
        pag["repeated_in_body"] = {}
        contagem = defaultdict(int)
        for l in corpo:
            if interno(l["destino"]) and l["destino"] != final:
                contagem[l["destino"]] += 1
        pag["repeated_in_body"] = {d: n for d, n in contagem.items() if n > 1}
        if final != url and final not in paginas:
            paginas[final] = dict(pag, url=final, status=200)
            status[final] = 200

    # Status of the targets that were not crawled (polite HEAD, redirects not followed).
    destinos = list(dict.fromkeys(a["target"] for a in arestas))
    sem_status = [d for d in destinos if d not in status]
    checados = 0
    for d in sem_status:
        if args.sem_status or checados >= args.max_urls:
            break
        if not robots.can_fetch(UA, d):
            status[d] = "robots"
            continue
        checados += 1
        try:
            r = rede.pede("HEAD", d, allow_redirects=False)
            if r.status_code in (405, 501):
                r = rede.pede("GET", d, allow_redirects=False, stream=True)
                r.close()
            status[d] = r.status_code
            if 300 <= r.status_code < 400 and r.headers.get("Location"):
                redireciona_para[d] = normaliza(urljoin(d, r.headers["Location"]), barra)
        except requests.RequestException as exc:
            status[d] = exc.__class__.__name__
    for a in arestas:
        a["status"] = status.get(a["target"], "")

    inicio = redireciona_para.get(inicio, inicio)
    return {"inicio": inicio, "host": host, "paginas": paginas, "arestas": arestas, "status": status,
            "redireciona_para": redireciona_para, "sitemap": sitemap_urls, "erros": erros_gerais,
            "robots": bloqueadas_robots, "requisicoes": rede.requisicoes, "eventos_429": rede.eventos_429,
            "nao_checados": max(0, len(sem_status) - checados) if not args.sem_status else len(sem_status),
            "limite_atingido": len(paginas) >= args.max_urls}


# ------------------------------------------------------------------ analysis
def analisa(res: dict, args) -> list[dict]:
    achados: list[dict] = []

    def add(nivel, regra, msg, **extra):
        achados.append({"severity": nivel, "rule": regra, "message": msg, **extra})

    paginas_html = {u: p for u, p in res["paginas"].items() if p.get("html") and p.get("final", u) == u}
    arestas = res["arestas"]
    entrada = defaultdict(set)
    for a in arestas:
        if a["source"] != a["target"]:
            entrada[a["target"]].add(a["source"])

    # Orphans from the sitemap.
    if res["sitemap"]:
        for u in res["sitemap"]:
            if host_de(u) == res["host"] and u != res["inicio"] and not entrada.get(u):
                add("WARNING", "orphan", f"orphan: in the sitemap and no crawled page links to it: {u}", url=u)

    # Few incoming links and depth.
    for u, p in sorted(paginas_html.items()):
        if u == res["inicio"]:
            continue
        n = len(entrada.get(u, ()))
        if n < args.min_inlinks and not (res["sitemap"] and u in res["sitemap"] and n == 0):
            add("WARNING", "few_inlinks", f"{n} incoming link(s) (minimum {args.min_inlinks}): {u}", url=u, inlinks=n)
        prof = p.get("depth")
        if prof is None:
            add("WARNING", "click_depth", f"not reachable by links from the start page (only in the sitemap): {u}", url=u)
        elif prof > args.max_depth:
            add("WARNING", "click_depth", f"depth {prof} (maximum {args.max_depth}): {u}", url=u, depth=prof)

    # Same URL linked 2+ times in the same body.
    for u, p in sorted(paginas_html.items()):
        for d, n in sorted(p.get("repeated_in_body", {}).items()):
            add("WARNING", "repeated_link", f"{d} linked {n}x in the body of {u}", url=u, target=d, count=n)

    # Generic anchors, conflicts and variety.
    genericas = defaultdict(set)
    por_ancora = defaultdict(set)
    por_destino = defaultdict(set)
    for a in arestas:
        k = chave_ancora(a["anchor"])
        if k in ANCORAS_GENERICAS:
            genericas[(a["anchor"], a["target"])].add(a["source"])
        elif a["in_body"] and a["anchor"] != "(no text)" and not a["anchor"].startswith("["):
            por_ancora[k].add(a["target"])
        if a["anchor"] != "(no text)":
            por_destino[a["target"]].add(a["anchor"].strip())
    for (ancora, destino), origens in sorted(genericas.items()):
        add("WARNING", "generic_anchor", f'generic anchor "{ancora}" -> {destino} (on {len(origens)} page(s))',
            anchor=ancora, target=destino, sources=sorted(origens))
    for k, destinos in sorted(por_ancora.items()):
        if len(destinos) > 1:
            add("WARNING", "anchor_conflict", f'anchor "{k}" points to {len(destinos)} URLs: {", ".join(sorted(destinos))}',
                anchor=k, targets=sorted(destinos))
    for d, ancoras in sorted(por_destino.items(), key=lambda x: -len(x[1])):
        if len(ancoras) >= args.max_ancoras:
            amostra = "; ".join(sorted(ancoras)[:6])
            add("INFO", "many_anchors", f"{d} receives {len(ancoras)} different anchors: {amostra}"
                + ("; ..." if len(ancoras) > 6 else ""), target=d, anchors=sorted(ancoras))

    # nofollow, tracking, redirects and broken links.
    vistos = set()
    for a in arestas:
        chave = (a["source"], a["target"])
        if a["nofollow"] and ("nf",) + chave not in vistos:
            vistos.add(("nf",) + chave)
            add("WARNING", "nofollow", f'rel=nofollow on an internal link: {a["source"]} -> {a["target"]} ("{a["anchor"]}")',
                source=a["source"], target=a["target"])
        rastreio = tem_rastreio(a["target"])
        if rastreio and ("utm",) + chave not in vistos:
            vistos.add(("utm",) + chave)
            add("WARNING", "tracking_parameter", f'tracking parameter ({", ".join(rastreio)}): {a["source"]} -> {a["target"]}',
                source=a["source"], target=a["target"])
    por_status = defaultdict(set)
    for a in arestas:
        por_status[a["target"]].add(a["source"])
    for d, origens in sorted(por_status.items()):
        st = res["status"].get(d, "")
        n = len(origens)
        if isinstance(st, int) and 300 <= st < 400:
            alvo = res["redireciona_para"].get(d, "?")
            add("WARNING", "redirect", f"{st} {d} -> {alvo} (linked from {n} page(s))",
                target=d, status=st, redirects_to=alvo, sources=sorted(origens))
        elif isinstance(st, int) and st >= 400:
            add("FAIL", "broken", f"{st} {d} (linked from {n} page(s), e.g. {sorted(origens)[0]})",
                target=d, status=st, sources=sorted(origens))
        elif isinstance(st, str) and st and st != "robots":
            add("FAIL", "broken", f"{st} {d} (no response; linked from {n} page(s))",
                target=d, status=st, sources=sorted(origens))
    return achados


# ------------------------------------------------------------------ output
TITULOS = {
    "broken": "Broken internal links (4xx/5xx/no response)",
    "redirect": "Internal links that redirect (3xx)",
    "nofollow": "rel=nofollow on internal links",
    "tracking_parameter": "Internal links with a tracking parameter",
    "orphan": "Orphan pages (in the sitemap, no incoming link)",
    "few_inlinks": "Few incoming links",
    "click_depth": "Click depth",
    "repeated_link": "Same URL linked 2+ times in the same body",
    "generic_anchor": "Generic anchors",
    "anchor_conflict": "Same anchor for different URLs",
    "many_anchors": "URLs with many different anchors",
}

# Internal argument name -> name written to "parameters" in the JSON report.
NOMES_PARAMETROS = {
    "barra_final": "trailing_slash", "sem_status": "no_status",
    "max_ancoras": "max_anchors", "limite_lista": "list_limit",
}


def imprime(res: dict, achados: list[dict], limite: int) -> None:
    html = [p for u, p in res["paginas"].items() if p.get("html") and p.get("final", u) == u]
    print(f"=== {NOME}: {res['inicio']} ===")
    print(f"{len(html)} HTML page(s) crawled | {len(res['arestas'])} internal link(s) | "
          f"{len({a['target'] for a in res['arestas']})} target(s) | {res['requisicoes']} request(s)")
    if res["sitemap"]:
        print(f"sitemap: {len(res['sitemap'])} URL(s)")
    for e in res["erros"]:
        print(f"  warning: {e}")
    if res["limite_atingido"]:
        print("  warning: --max-urls limit reached; incoming links and orphans may be underestimated")
    if res["robots"]:
        print(f"  warning: {len(res['robots'])} URL(s) blocked by robots.txt were not crawled")
    if res["nao_checados"]:
        print(f"  warning: {res['nao_checados']} target(s) without a checked status (limit or --no-status)")
    if res["eventos_429"]:
        print(f"  warning: {len(res['eventos_429'])} persistent 429 response(s); increase --delay")
    grupos = defaultdict(list)
    for a in achados:
        grupos[a["rule"]].append(a)
    for regra, titulo in TITULOS.items():
        itens = grupos.get(regra, [])
        if not itens:
            continue
        print(f"\n{titulo}: {len(itens)}")
        for a in itens[:limite]:
            print(f"  {a['severity']:<8} {a['message']}")
        if len(itens) > limite:
            print(f"  ... and {len(itens) - limite} more (see --json/--csv)")
    aten = sum(a["severity"] == "WARNING" for a in achados)
    fail = sum(a["severity"] == "FAIL" for a in achados)
    info = sum(a["severity"] == "INFO" for a in achados)
    print(f"\nSummary: FAIL {fail} | WARNING {aten} | INFO {info}")
    print("(Mechanical check. Thresholds are adjustable defaults, not an official search engine rule.)")


def falha_do_inicio(res: dict) -> str:
    """Why the start page was not read, or "". Without it, a clean report would be false."""
    pag = res["paginas"].get(res["inicio"], {})
    if pag.get("html"):
        return ""
    if pag.get("status") == "robots":
        return "blocked by robots.txt"
    if isinstance(pag.get("status"), str):
        return pag["status"]
    if pag.get("final_status", 200) != 200:
        return f"HTTP {pag['final_status']}"
    if pag.get("final") and host_de(pag["final"]) != host_de(res["inicio"]):
        return f"it redirects to another site: {pag['final']}"
    return "not an HTML page"


def main() -> None:
    ap = argparse.ArgumentParser(description="Internal link audit through a polite crawl of a single host.")
    ap.add_argument("url", nargs="?", help="start URL of the crawl")
    ap.add_argument("--sitemap", help="sitemap URL (or sitemap index); enables the orphan check")
    ap.add_argument("--max-urls", type=int, default=300, help="maximum pages crawled (default 300)")
    ap.add_argument("--delay", type=float, default=1.0, help="delay between requests in seconds (default 1.0)")
    ap.add_argument("--timeout", type=float, default=15.0, help="timeout per request in seconds (default 15)")
    ap.add_argument("--body-only", action="store_true", help="graph built only from links in the main content")
    ap.add_argument("--min-inlinks", type=int, default=2, help="minimum number of pages linking to each page (default 2)")
    ap.add_argument("--max-depth", type=int, default=3, help="maximum click depth from the start page (default 3)")
    ap.add_argument("--max-anchors", "--max-ancoras", dest="max_ancoras", metavar="N", type=int, default=5, help="number of different anchors from which a URL is listed (default 5)")
    ap.add_argument("--trailing-slash", "--barra-final", dest="barra_final", choices=("keep", "add", "remove"), default="keep",
                    help="trailing slash normalization: keep (default), add or remove")
    ap.add_argument("--no-status", "--sem-status", dest="sem_status", action="store_true", help="does not check the status of targets that were not crawled")
    ap.add_argument("--list-limit", "--limite-lista", dest="limite_lista", metavar="N", type=int, default=15, help="items per section in the terminal (default 15)")
    ap.add_argument("--csv", metavar="FILE", help="writes the edges (source, target, anchor, nofollow, status) as CSV")
    ap.add_argument("--json", metavar="FILE", help="writes the full report as JSON")
    ap.add_argument("--strict", action="store_true", help="exit code 1 if there is any WARNING or FAIL")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not args.url and not args.sitemap:
        ap.error("provide the start URL or --sitemap")
    for u in (args.url, args.sitemap):
        if u and not u.lower().startswith(("http://", "https://")):
            ap.error(f"invalid URL: {u}")

    res = audita(args)
    motivo = falha_do_inicio(res)
    if motivo:
        for e in res["erros"]:
            print(f"warning: {e}", file=sys.stderr)
        print(f"error: could not read the start page {res['inicio']}: {motivo}", file=sys.stderr)
        sys.exit(2)
    achados = analisa(res, args)
    imprime(res, achados, args.limite_lista)

    if args.csv:
        with open(args.csv, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["source", "target", "anchor", "nofollow", "status", "in_body"])
            for a in res["arestas"]:
                w.writerow([a["source"], a["target"], a["anchor"], int(a["nofollow"]), a["status"], int(a["in_body"])])
        print(f"CSV written to {args.csv}")
    if args.json:
        saida = {
            "tool": NOME, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "start_url": res["inicio"],
            "parameters": {NOMES_PARAMETROS.get(k, k): v for k, v in vars(args).items() if k not in ("csv", "json")},
            "pages": list(res["paginas"].values()), "sitemap": res["sitemap"],
            "findings": achados, "edges": res["arestas"], "requests": res["requisicoes"],
        }
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(saida, fh, ensure_ascii=False, indent=2)
        print(f"JSON written to {args.json}")
    if args.strict and any(a["severity"] in ("WARNING", "FAIL") for a in achados):
        sys.exit(1)


if __name__ == "__main__":
    main()
