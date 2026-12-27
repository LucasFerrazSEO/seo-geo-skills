#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
entity-sameas-check: audits the sameAs of the entities (Organization and
Person) declared in JSON-LD, with a cross-check on Wikidata.

WHAT IT DOES
    Takes one or more URLs (or local HTML files), extracts every
    <script type="application/ld+json"> block (including @graph and arrays)
    and finds the organization nodes (Organization, LocalBusiness,
    ProfessionalService, Corporation and common subtypes) and person nodes
    (Person). For each node:

    - lists the sameAs and flags duplicated URLs, http instead of https, URLs
      with a tracking parameter (utm_, fbclid, gclid...) and malformed URLs;
    - checks whether each sameAs URL responds (HEAD, with GET as fallback;
      follows redirects) and classifies it: OK, redirects, not verifiable by
      bot (999/401/403/persistent 429, typical of LinkedIn, Instagram,
      Facebook and X), 4xx error, 5xx error, timeout, no connection;
    - for a Wikidata sameAs (wikidata.org/wiki/Q...), queries the public API
      (wbgetentities) and checks: whether the item exists, was deleted or
      redirected; whether the label (pt/en) or an alias matches the name of
      the node (normalized); whether P856 (official website) points to the
      site domain; and which other sameAs profiles the item lists in its
      external identifier properties (partial reciprocity, using a small
      domain -> property map);
    - with several URLs, checks consistency between pages: the same @id with
      a different name or url, and the same name published with a different
      @id.

METHOD
    Born from maintaining the entity (Organization and Person) of
    lucasferrazseo.com and lucasferraz.com, including a real case of a deleted
    Wikidata item that stayed listed in sameAs without anyone noticing.
    Generalized for public use, with no site-specific or CMS-specific rule.

USAGE
    python entity_sameas_check.py https://example.com/
    python entity_sameas_check.py page.html
    python entity_sameas_check.py --urls https://example.com/ https://example.com/about/
    python entity_sameas_check.py https://example.com/ --json report.json
    python entity_sameas_check.py page.html --offline      # structural checks only
    python entity_sameas_check.py https://example.com/ --strict   # exit code 1 on any WARNING/FAIL

LIMITATIONS
    Does not run JavaScript: JSON-LD injected in the browser is not seen.
    Social profiles often block bots, so "not verifiable" is not an error, it
    is a request for a manual check. Wikidata reciprocity is partial: it only
    covers the properties in the internal map. Nothing here guarantees a
    Knowledge Panel, a Google position or a citation by AI.

Author: Lucas Ferraz (lucasferraz.com). Dependency: requests (see requirements.txt).
License: MIT.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
from urllib.parse import parse_qsl, urlparse

try:
    import requests
except ImportError:  # pragma: no cover
    print("The requests library is missing. Run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(2)

NOME = "entity-sameas-check"
UA = f"{NOME}/1.0 (+https://github.com/LucasFerrazSEO/{NOME})"
WIKIDATA_API = "https://www.wikidata.org/w/api.php"

TIPOS_ORG = {
    "Organization", "LocalBusiness", "ProfessionalService", "Corporation", "NGO",
    "OnlineBusiness", "OnlineStore", "NewsMediaOrganization", "EducationalOrganization",
    "MedicalOrganization", "GovernmentOrganization", "SportsOrganization", "Airline",
    "Consortium", "PerformingGroup", "ResearchOrganization", "WorkersUnion", "Store",
    "Restaurant", "FoodEstablishment", "LegalService", "Attorney", "AccountingService",
    "FinancialService", "HomeAndConstructionBusiness", "AutomotiveBusiness",
    "HealthAndBeautyBusiness", "RealEstateAgent", "MedicalBusiness", "MedicalClinic",
    "Dentist", "Physician", "Hospital", "LodgingBusiness", "TravelAgency",
    "EmploymentAgency", "EntertainmentBusiness", "SportsActivityLocation",
}
TIPOS_PESSOA = {"Person", "Patient"}

PARAMS_RASTREIO = re.compile(
    r"^(utm_[a-z]+|fbclid|gclid|gbraid|wbraid|msclkid|dclid|igshid|igsh|mc_cid|mc_eid|"
    r"_hsenc|_hsmi|yclid|twclid|ttclid|li_fat_id|si|ref_src|ref)$",
    re.I,
)

# Domains that often refuse bots: 401/403/429/999 become "not verifiable".
BLOQUEIAM_BOT = (
    "linkedin.com", "instagram.com", "facebook.com", "fb.com", "x.com",
    "twitter.com", "tiktok.com", "threads.net", "pinterest.com", "medium.com",
)

# Small map: domain -> external identifier property on Wikidata.
PROP_NOMES = {
    "P2002": "X/Twitter", "P2013": "Facebook", "P4264": "LinkedIn (company)",
    "P6634": "LinkedIn (person)", "P2003": "Instagram", "P2397": "YouTube (channel)",
    "P11245": "YouTube (handle)", "P2037": "GitHub", "P856": "official website",
}

ORDEM_NIVEL = {"OK": 0, "INFO": 1, "WARNING": 2, "FAIL": 3}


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
    """Polite HTTP session: identifiable User-Agent, delay and 429 handling."""

    def __init__(self, delay: float, timeout: float, offline: bool = False):
        self.delay = max(0.0, delay)
        self.timeout = timeout
        self.offline = offline
        self.sessao = requests.Session()
        self.sessao.headers.update({"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
        self._ultima = 0.0
        self.requisicoes = 0

    def _espera(self) -> None:
        falta = self.delay - (time.monotonic() - self._ultima)
        if falta > 0:
            time.sleep(falta)
        self._ultima = time.monotonic()

    def pede(self, metodo: str, url: str, **kw) -> requests.Response:
        kw.setdefault("timeout", self.timeout)
        for tentativa in range(2):
            self._espera()
            self.requisicoes += 1
            resp = self.sessao.request(metodo, url, **kw)
            if resp.status_code == 429 and tentativa == 0:
                espera = resp.headers.get("Retry-After", "")
                segundos = int(espera) if espera.isdigit() else 10
                time.sleep(min(max(segundos, 1), 30))
                continue
            return resp
        return resp


# ------------------------------------------------------------------- utilities
def normaliza_nome(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c)).casefold()
    return " ".join(re.sub(r"[^0-9a-z]+", " ", texto).split())


def host_base(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    for prefixo in ("www.", "m.", "mobile."):
        if host.startswith(prefixo):
            host = host[len(prefixo):]
    return host


def mesmo_dominio(a: str, b: str) -> bool:
    return bool(a) and bool(b) and (a == b or a.endswith("." + b) or b.endswith("." + a))


def chave_url(url: str) -> str:
    """Comparable form of a URL (scheme and trailing slash ignored)."""
    p = urlparse(url.strip())
    return f"{host_base(url)}{p.path.rstrip('/')}".casefold() + (f"?{p.query}" if p.query else "")


def como_lista(valor) -> list:
    if valor is None:
        return []
    return valor if isinstance(valor, list) else [valor]


def tipos_do_no(no: dict) -> list[str]:
    tipos = []
    for t in como_lista(no.get("@type")):
        if isinstance(t, str):
            tipos.append(t.rsplit("/", 1)[-1].rsplit(":", 1)[-1])
    return tipos


def texto_de(valor) -> str:
    if isinstance(valor, list):
        valor = valor[0] if valor else ""
    if isinstance(valor, dict):
        valor = valor.get("@value") or valor.get("@id") or ""
    return str(valor).strip() if valor else ""


def dominio_bloqueia(url: str) -> bool:
    return any(mesmo_dominio(host_base(url), d) for d in BLOQUEIAM_BOT)


# ------------------------------------------------------------- JSON-LD reading
RE_SCRIPT = re.compile(
    r"<script\b[^>]*type\s*=\s*[\"']?application/ld\+json[\"']?[^>]*>(.*?)</script>",
    re.I | re.S,
)


def extrai_blocos(html: str) -> tuple[list, list[str]]:
    blocos, erros = [], []
    for i, m in enumerate(RE_SCRIPT.finditer(html), 1):
        bruto = m.group(1).strip()
        bruto = re.sub(r"^\s*(<!--|<!\[CDATA\[)", "", bruto)
        bruto = re.sub(r"(-->|\]\]>)\s*$", "", bruto).strip()
        if not bruto:
            continue
        try:
            blocos.append(json.loads(bruto))
        except json.JSONDecodeError as exc:
            erros.append(f"invalid JSON-LD block {i}: {exc.msg} (line {exc.lineno})")
    return blocos, erros


def percorre(valor, saida: list) -> None:
    if isinstance(valor, list):
        for item in valor:
            percorre(item, saida)
    elif isinstance(valor, dict):
        tipos = tipos_do_no(valor)
        if any(t in TIPOS_ORG or t in TIPOS_PESSOA for t in tipos):
            saida.append(valor)
        for chave, filho in valor.items():
            if chave != "@context":
                percorre(filho, saida)


def classe_do_no(tipos: list[str]) -> str:
    return "Person" if any(t in TIPOS_PESSOA for t in tipos) and not any(t in TIPOS_ORG for t in tipos) else "Organization"


def carrega_fonte(fonte: str, rede: Rede) -> tuple[str, str, str]:
    """Returns (html, final_url, error)."""
    if os.path.isfile(fonte):
        with open(fonte, encoding="utf-8", errors="replace") as fh:
            return fh.read(), "", ""
    if not fonte.lower().startswith(("http://", "https://")):
        return "", "", "not an existing file nor an http(s) URL"
    if rede.offline:
        return "", "", "--offline mode does not fetch URLs"
    try:
        resp = rede.pede("GET", fonte, allow_redirects=True)
    except requests.RequestException as exc:
        return "", "", f"fetch failed: {exc.__class__.__name__}"
    if resp.status_code >= 400:
        return "", resp.url, f"HTTP {resp.status_code}"
    return decode_html(resp.content, resp.headers.get("Content-Type", "")), resp.url, ""


# ------------------------------------------------------------- URL check
def checa_url(url: str, rede: Rede, cache: dict) -> dict:
    if url in cache:
        return cache[url]
    res = {"url": url, "status": None, "final_url": url, "class": "", "severity": "OK", "detail": ""}
    try:
        resp = rede.pede("HEAD", url, allow_redirects=True)
        if resp.status_code in (400, 403, 404, 405, 501) or resp.status_code >= 500:
            resp = rede.pede("GET", url, allow_redirects=True, stream=True)
            resp.close()
        res["status"] = resp.status_code
        res["final_url"] = resp.url
        primeiro = resp.history[0].status_code if resp.history else None
        cod = resp.status_code
        if cod == 999 or (cod in (401, 403, 429) and dominio_bloqueia(url)):
            res.update({"class": "not verifiable by bot", "severity": "INFO",
                        "detail": f"HTTP {cod}: the site refuses bots; check in a browser"})
        elif cod in (401, 403):
            res.update({"class": "not verifiable by bot", "severity": "INFO",
                        "detail": f"HTTP {cod}: access denied to the bot; check in a browser"})
        elif cod == 429:
            res.update({"class": "rate limited", "severity": "INFO",
                        "detail": "HTTP 429 even after waiting; check later"})
        elif 200 <= cod < 300:
            if resp.history and chave_url(resp.url) != chave_url(url):
                res.update({"class": "redirects", "severity": "INFO",
                            "detail": f"{primeiro} -> {resp.url} (consider using the final URL)"})
            else:
                res.update({"class": "OK", "severity": "OK", "detail": f"HTTP {cod}"})
        elif 300 <= cod < 400:
            res.update({"class": "redirects", "severity": "WARNING", "detail": f"HTTP {cod} with no final destination"})
        elif 400 <= cod < 500:
            res.update({"class": "4xx error", "severity": "FAIL", "detail": f"HTTP {cod}: profile missing or removed"})
        else:
            res.update({"class": "5xx error", "severity": "WARNING", "detail": f"HTTP {cod}: server error, try again later"})
    except requests.Timeout:
        res.update({"class": "timeout", "severity": "WARNING", "detail": f"no response in {rede.timeout:g} s"})
    except requests.RequestException as exc:
        res.update({"class": "no connection", "severity": "FAIL", "detail": exc.__class__.__name__})
    cache[url] = res
    return res


# ------------------------------------------------------------------ Wikidata
RE_QID = re.compile(r"wikidata\.org/(?:wiki|entity)/(Q\d+)", re.I)


def qid_de(url: str) -> str:
    m = RE_QID.search(url)
    return m.group(1).upper() if m else ""


def identificador_do_perfil(url: str) -> tuple[str, str]:
    """(property, identifier) of a profile, using the domain -> property map."""
    p = urlparse(url)
    host = host_base(url)
    seg = [s for s in p.path.split("/") if s]
    if not seg:
        return "", ""
    if mesmo_dominio(host, "twitter.com") or mesmo_dominio(host, "x.com"):
        return "P2002", seg[0].lstrip("@")
    if mesmo_dominio(host, "facebook.com"):
        if seg[0] == "profile.php":
            return "P2013", dict(parse_qsl(p.query)).get("id", "")
        return "P2013", seg[0]
    if mesmo_dominio(host, "linkedin.com") and len(seg) >= 2:
        if seg[0] == "company":
            return "P4264", seg[1]
        if seg[0] == "in":
            return "P6634", seg[1]
    if mesmo_dominio(host, "instagram.com"):
        return "P2003", seg[0]
    if mesmo_dominio(host, "youtube.com"):
        if seg[0] == "channel" and len(seg) >= 2:
            return "P2397", seg[1]
        if seg[0].startswith("@"):
            return "P11245", seg[0][1:]
    if mesmo_dominio(host, "github.com"):
        return "P2037", seg[0]
    return "", ""


def valores_claim(entidade: dict, prop: str) -> list[str]:
    valores = []
    for c in entidade.get("claims", {}).get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if isinstance(v, str):
            valores.append(v)
    return valores


def busca_wikidata(qids: list[str], rede: Rede) -> tuple[dict, str]:
    """Returns ({requested_qid: entity or {"missing": True}}, error)."""
    saida: dict = {}
    for i in range(0, len(qids), 50):
        lote = qids[i:i + 50]
        try:
            resp = rede.pede("GET", WIKIDATA_API, params={
                "action": "wbgetentities", "ids": "|".join(lote), "format": "json",
                "props": "info|labels|aliases|claims", "languages": "pt|pt-br|en|mul",
            })
            dados = resp.json()
        except (requests.RequestException, ValueError) as exc:
            return saida, f"Wikidata API unavailable ({exc.__class__.__name__})"
        if "error" in dados:
            # One missing id breaks the whole batch: query one by one.
            if len(lote) > 1:
                for q in lote:
                    parcial, erro = busca_wikidata([q], rede)
                    saida.update(parcial)
                    if erro:
                        return saida, erro
                continue
            saida[lote[0]] = {"missing": True, "erro_api": dados["error"].get("info", "")}
            continue
        entidades = dados.get("entities", {})
        for q in lote:
            ent = entidades.get(q)
            if ent is None:
                for outra in entidades.values():
                    if outra.get("redirects", {}).get("from") == q:
                        ent = outra
                        break
            if ent is None:
                ent = {"missing": True}
            elif "missing" in ent:
                ent = {"missing": True}
            saida[q] = ent
    return saida, ""


def avalia_wikidata(qid: str, ent: dict, nomes: set[str], dominio_site: str, same_as: list[str]) -> list[tuple[str, str]]:
    achados: list[tuple[str, str]] = []
    if ent.get("missing"):
        achados.append(("FAIL", f"Wikidata {qid}: the item does not exist (deleted or wrong id); remove it from sameAs"))
        return achados
    id_real = ent.get("id", qid)
    if id_real != qid:
        achados.append(("WARNING", f"Wikidata {qid}: redirected to {id_real} (merged item); update the sameAs"))
    rotulos = {lang: v.get("value", "") for lang, v in ent.get("labels", {}).items()}
    apelidos = [a.get("value", "") for lista in ent.get("aliases", {}).values() for a in lista]
    nomes_norm = {normaliza_nome(n) for n in nomes if n}
    rot_norm = {normaliza_nome(v) for v in rotulos.values() if v}
    ali_norm = {normaliza_nome(v) for v in apelidos if v}
    exibe = " / ".join(f"{k}: {v}" for k, v in rotulos.items()) or "no pt/en label"
    if not nomes_norm:
        achados.append(("INFO", f"Wikidata {id_real}: node has no name to compare ({exibe})"))
    elif nomes_norm & rot_norm:
        achados.append(("OK", f"Wikidata {id_real}: label matches the name ({exibe})"))
    elif nomes_norm & ali_norm:
        achados.append(("INFO", f"Wikidata {id_real}: name matches only an alias, not the label ({exibe})"))
    else:
        achados.append(("WARNING", f"Wikidata {id_real}: label ({exibe}) does not match the name of the node"))
    sites = valores_claim(ent, "P856")
    if not sites:
        achados.append(("WARNING", f"Wikidata {id_real}: no P856 (official website)"))
    elif dominio_site and any(mesmo_dominio(host_base(s), dominio_site) for s in sites):
        achados.append(("OK", f"Wikidata {id_real}: P856 points to {dominio_site}"))
    elif dominio_site:
        achados.append(("WARNING", f"Wikidata {id_real}: P856 = {', '.join(sites)}, not {dominio_site}"))
    # Partial reciprocity, using the domain -> property map.
    listados, faltam = [], []
    for u in same_as:
        prop, ident = identificador_do_perfil(u)
        if not prop or not ident:
            continue
        valores = {v.casefold() for v in valores_claim(ent, prop)}
        (listados if ident.casefold() in valores else faltam).append(f"{PROP_NOMES[prop]} ({prop})")
    if listados or faltam:
        total = len(listados) + len(faltam)
        msg = f"Wikidata {id_real}: lists {len(listados)} of {total} sameAs profile(s)"
        if faltam:
            msg += f"; missing: {', '.join(faltam)}"
        achados.append(("OK" if not faltam else "INFO", msg))
    return achados


# ------------------------------------------------------------------ main
def audita(fontes: list[str], rede: Rede, max_urls: int, sem_wikidata: bool, todos: bool = False) -> dict:
    paginas, entidades = [], {}
    ordem: list[str] = []
    for fonte in fontes:
        html, url_final, erro = carrega_fonte(fonte, rede)
        pag = {"source": fonte, "final_url": url_final, "error": erro, "blocks": 0, "jsonld_errors": [], "nodes": 0}
        paginas.append(pag)
        if erro:
            continue
        blocos, erros = extrai_blocos(html)
        pag.update(blocks=len(blocos), jsonld_errors=erros)
        nos: list = []
        percorre(blocos, nos)
        pag["nodes"] = len(nos)
        base_pagina = url_final or fonte
        for i, no in enumerate(nos):
            tipos = tipos_do_no(no)
            ident = texto_de(no.get("@id"))
            chave = ident or f"{base_pagina}#sem-id-{i}"
            ent = entidades.get(chave)
            if ent is None:
                ent = entidades[chave] = {
                    "id": ident, "tipos": [], "classe": classe_do_no(tipos), "paginas": [],
                    "nomes": {}, "urls": {}, "same_as": [], "ocorrencias_same_as": [],
                }
                ordem.append(chave)
            for t in tipos:
                if t not in ent["tipos"]:
                    ent["tipos"].append(t)
            if base_pagina not in ent["paginas"]:
                ent["paginas"].append(base_pagina)
            nome, url = texto_de(no.get("name")), texto_de(no.get("url"))
            if nome:
                ent["nomes"].setdefault(nome, [])
                if base_pagina not in ent["nomes"][nome]:
                    ent["nomes"][nome].append(base_pagina)
            if url:
                ent["urls"].setdefault(url, [])
                if base_pagina not in ent["urls"][url]:
                    ent["urls"][url].append(base_pagina)
            for alt in como_lista(no.get("alternateName")):
                if isinstance(alt, str):
                    ent.setdefault("apelidos", set()).add(alt)
            sa = [texto_de(s) for s in como_lista(no.get("sameAs")) if texto_de(s)]
            if sa:
                ent["ocorrencias_same_as"].append((base_pagina, sa))
            for s in sa:
                if s not in ent["same_as"]:
                    ent["same_as"].append(s)

    cache_http: dict = {}
    checadas = 0
    qids = sorted({qid_de(s) for c in ordem for s in entidades[c]["same_as"] if qid_de(s)})
    wd, erro_wd = ({}, "") if (sem_wikidata or rede.offline or not qids) else busca_wikidata(qids, rede)

    for chave in ordem:
        ent = entidades[chave]
        achados: list[tuple[str, str]] = []
        ent["secundario"] = not ent["id"] and not todos
        if ent["secundario"]:
            # Node without @id (review author, cited publisher...): left out of the default report.
            ent["itens_same_as"], ent["achados"] = [], []
            continue
        if not ent["id"]:
            achados.append(("INFO", "node without @id: other pages and the graph cannot reference this entity"))
        if not ent["nomes"]:
            achados.append(("WARNING", "node without name"))
        if len(ent["nomes"]) > 1:
            detalhe = "; ".join(f'"{n}" on {len(p)} page(s)' for n, p in ent["nomes"].items())
            achados.append(("WARNING", f"same @id with a different name: {detalhe}"))
        if len({chave_url(u) for u in ent["urls"]}) > 1:
            achados.append(("WARNING", f"same @id with a different url: {', '.join(ent['urls'])}"))
        if not ent["same_as"]:
            achados.append(("INFO", "no sameAs"))
        for pagina, lista in ent["ocorrencias_same_as"]:
            vistos: dict = {}
            for s in lista:
                vistos.setdefault(chave_url(s), []).append(s)
            for iguais in vistos.values():
                if len(iguais) > 1:
                    achados.append(("WARNING", f"duplicated sameAs ({len(iguais)}x): {iguais[0]}"))
        dominio_site = host_base(next(iter(ent["urls"]), "") or (ent["paginas"][0] if ent["paginas"] else ""))
        itens = []
        for s in ent["same_as"]:
            p = urlparse(s)
            item = {"url": s, "severity": "OK", "details": []}
            if p.scheme not in ("http", "https") or not p.netloc:
                item["severity"] = "FAIL"
                item["details"].append("malformed URL or no http(s) scheme")
                itens.append(item)
                continue
            if p.scheme == "http":
                item["severity"] = "WARNING"
                item["details"].append("uses http instead of https")
            rastreio = [k for k, _ in parse_qsl(p.query, keep_blank_values=True) if PARAMS_RASTREIO.match(k)]
            if rastreio:
                item["severity"] = "WARNING"
                item["details"].append(f"tracking parameter: {', '.join(rastreio)}")
            qid = qid_de(s)
            if qid:
                item["wikidata"] = qid
                if qid in wd:
                    for nivel, msg in avalia_wikidata(qid, wd[qid], set(ent["nomes"]) | ent.get("apelidos", set()),
                                                      dominio_site, ent["same_as"]):
                        achados.append((nivel, msg))
                        if ORDEM_NIVEL[nivel] >= ORDEM_NIVEL["WARNING"]:
                            item["severity"] = max(item["severity"], nivel, key=ORDEM_NIVEL.get)
                elif erro_wd:
                    achados.append(("INFO", f"Wikidata {qid}: {erro_wd}"))
            elif not rede.offline and checadas < max_urls:
                checadas += s not in cache_http
                r = checa_url(s, rede, cache_http)
                item["http"] = r
                item["details"].append(f"{r['class']}: {r['detail']}")
                item["severity"] = max(item["severity"], r["severity"], key=ORDEM_NIVEL.get)
            elif not rede.offline:
                item["details"].append(f"not checked (--max-urls limit {max_urls})")
            itens.append(item)
        ent["itens_same_as"] = itens
        ent["achados"] = achados

    # Consistency between pages: same name with a different @id.
    cruzados = []
    por_nome: dict = {}
    for chave in ordem:
        ent = entidades[chave]
        if not ent["id"]:
            continue
        for n in ent["nomes"]:
            por_nome.setdefault((ent["classe"], normaliza_nome(n)), set()).add(ent["id"])
    for (classe, nome), ids in sorted(por_nome.items()):
        if len(ids) > 1 and nome:
            cruzados.append(("WARNING", f'{classe} "{nome}" published with {len(ids)} different @id values: {", ".join(sorted(ids))}'))

    return {"paginas": paginas, "entidades": [entidades[c] for c in ordem], "cruzados": cruzados,
            "requisicoes": rede.requisicoes}


def nivel_entidade(ent: dict) -> str:
    niveis = [n for n, _ in ent["achados"]] + [i["severity"] for i in ent["itens_same_as"]]
    return max(niveis, key=ORDEM_NIVEL.get) if niveis else "OK"


def imprime(res: dict) -> tuple[int, int]:
    aten = fail = 0
    print(f"=== {NOME} ===")
    for pag in res["paginas"]:
        destino = f" -> {pag['final_url']}" if pag["final_url"] and pag["final_url"] != pag["source"] else ""
        if pag["error"]:
            print(f"  FAIL     {pag['source']}{destino}: {pag['error']}")
            fail += 1
            continue
        print(f"  page     {pag['source']}{destino}: {pag['blocks']} JSON-LD block(s), {pag['nodes']} entity node(s)")
        for e in pag["jsonld_errors"]:
            print(f"  FAIL     {e}")
            fail += 1
    secundarios = [e for e in res["entidades"] if e.get("secundario")]
    for ent in res["entidades"]:
        if ent.get("secundario"):
            continue
        nome = " / ".join(ent["nomes"]) or "(no name)"
        print(f"\n[{'/'.join(ent['tipos'])}] {nome}")
        print(f"  @id: {ent['id'] or '(no @id)'}")
        if ent["urls"]:
            print(f"  url: {', '.join(ent['urls'])}")
        print(f"  pages: {len(ent['paginas'])} | sameAs: {len(ent['same_as'])}")
        for item in ent["itens_same_as"]:
            det = "; ".join(item["details"]) or ("Wikidata (see below)" if item.get("wikidata") else "structure OK")
            print(f"  {item['severity']:<8} {item['url']}  [{det}]")
            if not item.get("wikidata"):  # Wikidata findings are counted below
                aten += item["severity"] == "WARNING"
                fail += item["severity"] == "FAIL"
        for nivel, msg in ent["achados"]:
            print(f"  {nivel:<8} {msg}")
            aten += nivel == "WARNING"
            fail += nivel == "FAIL"
    if res["cruzados"]:
        print("\nConsistency between pages:")
        for nivel, msg in res["cruzados"]:
            print(f"  {nivel:<8} {msg}")
            aten += nivel == "WARNING"
    if secundarios:
        print(f"\n{len(secundarios)} node(s) without @id omitted (review author, cited publisher and similar); "
              "use --all to audit these nodes too.")
    total = len(res["entidades"]) - len(secundarios)
    print(f"\nSummary: {total} entity(ies) audited | WARNING {aten} | FAIL {fail} | {res['requisicoes']} request(s)")
    print("(\"not verifiable by bot\" asks for a manual check in a browser; it is not an error.)")
    return aten, fail


def serializa(res: dict) -> dict:
    ents = []
    for e in res["entidades"]:
        if e.get("secundario"):
            continue
        ents.append({
            "id": e["id"], "types": e["tipos"], "class": e["classe"], "severity": nivel_entidade(e),
            "names": e["nomes"], "urls": e["urls"], "pages": e["paginas"],
            "same_as": e["itens_same_as"],
            "findings": [{"severity": n, "message": m} for n, m in e["achados"]],
        })
    return {"tool": NOME, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "pages": res["paginas"], "entities": ents,
            "consistency": [{"severity": n, "message": m} for n, m in res["cruzados"]],
            "requests": res["requisicoes"]}


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Audits the sameAs of Organization and Person entities in JSON-LD, with a Wikidata cross-check.")
    ap.add_argument("fontes", nargs="*", metavar="sources", help="URL(s) or local HTML file(s)")
    ap.add_argument("--urls", nargs="+", default=[], help="several URLs, to check consistency between pages")
    ap.add_argument("--json", metavar="FILE", help="writes the full report as JSON")
    ap.add_argument("--strict", action="store_true", help="exit code 1 if there is any WARNING or FAIL")
    ap.add_argument("--offline", action="store_true", help="no network access (local files and structural checks only)")
    ap.add_argument("--all", "--todos", dest="todos", action="store_true", help="also audits nodes without @id (omitted by default)")
    ap.add_argument("--no-wikidata", "--sem-wikidata", dest="sem_wikidata", action="store_true", help="does not query the Wikidata API")
    ap.add_argument("--delay", type=float, default=1.0, help="delay between requests in seconds (default 1.0)")
    ap.add_argument("--timeout", type=float, default=15.0, help="timeout per request in seconds (default 15)")
    ap.add_argument("--max-urls", type=int, default=50, help="maximum sameAs URLs checked over HTTP (default 50)")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    fontes = list(dict.fromkeys(args.fontes + args.urls))
    if not fontes:
        ap.error("provide at least one URL or HTML file")
    rede = Rede(args.delay, args.timeout, args.offline)
    res = audita(fontes, rede, args.max_urls, args.sem_wikidata, args.todos)
    aten, fail = imprime(res)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(serializa(res), fh, ensure_ascii=False, indent=2, default=list)
        print(f"JSON written to {args.json}")
    if args.strict and (aten or fail):
        sys.exit(1)


if __name__ == "__main__":
    main()
