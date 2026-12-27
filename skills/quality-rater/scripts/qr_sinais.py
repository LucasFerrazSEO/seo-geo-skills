# -*- coding: utf-8 -*-
"""qr_sinais.py — fatos da página extraídos por código (zero LLM).

Entrada: HTML bruto + URL + cabeçalhos. Saída: dict de fatos, blocos do
conteúdo principal (MC) e afirmações candidatas à checagem de exatidão.
Vocabulário em português e inglês. Nada aqui julga: só mede.
"""
import json
import re
from datetime import date, datetime
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, NavigableString, Comment

try:
    import lxml  # noqa: F401
    PARSER = "lxml"
except ImportError:  # pragma: no cover
    PARSER = "html.parser"

# ---------------------------------------------------------------- vocabulário
STOP = {
    "pt": set("de a o que e do da em um para com não uma os no se na por mais as dos como mas ao ele das à seu sua ou "
              "quando muito nos já eu também só pelo pela até isso ela entre depois sem mesmo aos seus quem nas me esse "
              "eles você essa num nem suas meu às minha numa pelos elas qual nós lhe deles essas esses pelas este dele "
              "são é foi está ser tem".split()),
    "en": set("the of and to in is that it for was on are as with his they at be this from have or one had by but not "
              "what all were we when your can said there use an each which she do how their if will up other about out "
              "many then them these so some her would make like him into has more".split()),
    "es": set("de la que el en y a los del se las por un para con no una su al lo como más pero sus le ya o este sí "
              "porque esta entre cuando muy sin sobre también me hasta hay donde quien desde todo nos durante todos uno "
              "les ni contra otros ese eso ante ellos e esto mí antes algunos qué unos yo otro otras".split()),
}

RE_LINK = {
    "sobre": r"\b(sobre|quem somos|a empresa|nossa hist[oó]ria|institucional|about|who we are|autor)\b",
    "contato": r"\b(contato|fale conosco|fale com|atendimento|contact|orçamento|orcamento)\b",
    "privacidade": r"(privacidade|privacy|lgpd|cookies)",
    "termos": r"(termos|terms|condi[cç][oõ]es)",
    "troca_frete": r"(troca|devolu|frete|entrega|shipping|returns|refund|reembolso)",
    "editorial": r"(pol[ií]tica editorial|editorial|corre[cç][oõ]es|metodologia|como avaliamos)",
}
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
RE_FONE = re.compile(r"(?:\+?55[\s.-]?)?\(?\b\d{2}\)?[\s.-]?9?\d{4}[\s.-]?\d{4}\b")
RE_CEP = re.compile(r"\b\d{5}-\d{3}\b")
RE_CONSELHO = re.compile(r"\b(CRM|OAB|CRC|CREA|CRP|CRO|CRN|CRF|CREFITO|COREN|CRMV|CAU)[\s/-]*(?:[A-Z]{2})?[\s/-]*n?[º°.]?\s*\d{3,7}", re.I)
RE_CNPJ = re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")
MESES = "janeiro fevereiro março marco abril maio junho julho agosto setembro outubro novembro dezembro".split()
N_MES = {m: i for i, m in enumerate([x for x in MESES if x != "marco"], 1)}
N_MES["marco"] = 3
RE_DATA_PT =re.compile(r"\b(\d{1,2})(?:º)? de (" + "|".join(MESES) + r")(?: de)? (\d{4})\b", re.I)
RE_DATA_NUM = re.compile(r"\b(\d{1,2})/(\d{1,2})/(20\d{2})\b")
RE_ANO = re.compile(r"\b(19[89]\d|20[0-4]\d)\b")

REDES_ANUNCIO = ("googlesyndication", "doubleclick", "adsbygoogle", "taboola", "outbrain", "amazon-adsystem",
                 "mgid.com", "adnxs", "criteo", "pubmatic", "rubiconproject", "revcontent", "propellerads")
AFILIADO = ("amzn.to", "tag=", "hotmart.com", "go.hotmart", "shareasale", "awin1.com", "lomadee", "monetizze",
            "eduzz", "kiwify", "clickbank", "ref=", "aff_id", "affiliate")
RE_DIVULGA = re.compile(r"(publicidade|patrocinad|publieditorial|link[s]? de afiliad|conteúdo de marca|"
                        r"sponsored|advertisement|affiliate link|paid partnership)", re.I)
RE_IA = re.compile(r"(como um modelo de linguagem|como uma ia|como uma inteligência artificial|não tenho acesso a "
                   r"informações em tempo real|até a minha última atualização|as an ai language model|"
                   r"i don'?t have access to real-?time|as of my last (knowledge )?update|regenerate response|"
                   r"espero que isso ajude!|claro! aqui está)", re.I)
RE_PAYWALL = re.compile(r"(assine para continuar|conteúdo exclusivo para assinantes|faça login para (ler|continuar)|"
                        r"subscribe to (read|continue)|sign in to (read|continue)|já é assinante)", re.I)
RE_ERRO = re.compile(r"(página não encontrada|pagina nao encontrada|erro 404|error 404|page not found|"
                     r"não foi possível encontrar|503 service|502 bad gateway)", re.I)
RE_BOT = re.compile(r"(just a moment|checking your browser|verify you are human|access denied|captcha|"
                    r"attention required)", re.I)
RE_ISCA = re.compile(r"(você não vai acreditar|voce nao vai acreditar|chocante|inacreditável|o segredo que|"
                     r"médicos odeiam|you won'?t believe|shocking|doctors hate)", re.I)
RE_FORTE = re.compile(r"(garant|100%|\bsempre\b|\bnunca\b|\bo melhor\b|\ba melhor\b|\bo maior\b|\ba maior\b|"
                      r"\b[oa] únic[oa]\b|nº ?1|número 1|\blíder\b|comprovad|cientificamente|\bcura\b|milagr|"
                      r"sem risco|resultado[s]? garantid)", re.I)
RE_NUM = re.compile(r"(\d+[.,]?\d*\s?%|R\$\s?\d|US\$\s?\d|\b\d{1,3}(?:\.\d{3})+\b|\b\d+\+|\b\d+ (?:anos|dias|"
                    r"horas|meses|clientes|avaliações|empresas|vezes)\b)", re.I)
SENSIVEL = re.compile(r"(senha|password|cpf|cart[aã]o|card.?number|cvv|cvc|ssn|rg\b|conta.?banc)", re.I)

YMYL = {
    "saude": r"(sintoma|doença|tratamento|diagn[oó]stic|medicament|rem[eé]dio|dosagem|cirurgia|c[aâ]ncer|"
             r"gravidez|sa[uú]de mental|depress[aã]o|ansiedade|suic[ií]d|vacina|dieta|emagrec|nutri[cç]|"
             r"m[eé]dic[oa]|cl[ií]nica|hospital|terapia|psiqui|odonto|primeiros socorros|symptom|disease|"
             r"treatment|medication|surgery|health)",
    "financas": r"(investiment|empr[eé]stimo|financiamento|cr[eé]dito|juros|imposto|aposentadoria|seguro|"
                r"previd[eê]ncia|a[cç][oõ]es|bolsa de valores|cripto|bitcoin|d[ií]vida|banc[oá]|cons[oó]rcio|"
                r"declara[cç][aã]o de imposto|contabilidade|loan|mortgage|invest|tax|insurance|retirement)",
    "sociedade": r"(elei[cç]|voto|candidat|governo|lei\b|legisla|direitos|processo judicial|advogad|"
                 r"jur[ií]dic|div[oó]rcio|guarda|heran[cç]a|imigra[cç]|visto|not[ií]cia|election|"
                 r"lawsuit|legal advice|immigration)",
    "seguranca": r"(seguran[cç]a|acidente|inc[eê]ndio|el[eé]tric|g[aá]s|arma|veneno|t[oó]xic|emerg[eê]ncia|"
                 r"evacua|freio|airbag|safety|hazard|poison|emergency)",
}

RUIDO_TAGS = ["script", "style", "noscript", "svg", "template", "iframe", "nav", "footer", "aside", "form",
              "select", "dialog"]
RE_RUIDO = re.compile(r"(cookie|consent|lgpd|breadcrumb|share|social|related|relacionad|sidebar|widget|"
                      r"newsletter|popup|modal|offcanvas|skip-link|menu|navbar|footer|rodape|whatsapp-float|"
                      r"comment)", re.I)
BLOCO = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "blockquote", "dt", "dd", "div", "section",
         "article", "main", "figcaption", "summary", "details", "pre", "body", "span", "a", "strong", "em", "label",
         "caption", "address"}
INLINE = {"span", "a", "strong", "em", "b", "i", "u", "small", "sup", "sub", "mark", "label", "code", "abbr", "time",
          "cite", "q"}


def _txt(s):
    return re.sub(r"\s+", " ", s or "").strip()


def _palavras(s):
    return re.findall(r"[A-Za-zÀ-ÿ0-9]+", s or "")


def idioma(texto):
    toks = [t.lower() for t in _palavras(texto)][:4000]
    if len(toks) < 20:
        return {"lang": None, "conf": 0}
    pts = {k: sum(1 for t in toks if t in v) / len(toks) for k, v in STOP.items()}
    ordem = sorted(pts.items(), key=lambda x: -x[1])
    return {"lang": ordem[0][0], "conf": round(ordem[0][1] - ordem[1][1], 3), "taxas": {k: round(v, 3) for k, v in pts.items()}}


# --------------------------------------------------------------------- schema
def _jsonld(soup):
    nos = []
    for s in soup.find_all("script", type=re.compile("ld\\+json", re.I)):
        try:
            d = json.loads(s.string or s.get_text() or "")
        except Exception:  # noqa: BLE001
            continue
        pilha = [d]
        while pilha:
            x = pilha.pop()
            if isinstance(x, list):
                pilha.extend(x)
            elif isinstance(x, dict):
                if "@type" in x:
                    nos.append(x)
                pilha.extend(v for v in x.values() if isinstance(v, (dict, list)))
    return nos


def _tipos(no):
    t = no.get("@type")
    return t if isinstance(t, list) else [t]


def _nome(x):
    if isinstance(x, str):
        return x
    if isinstance(x, list) and x:
        return _nome(x[0])
    if isinstance(x, dict):
        return x.get("name")
    return None


ARTIGO = {"Article", "BlogPosting", "NewsArticle", "TechArticle", "Report", "ScholarlyArticle", "MedicalWebPage",
          "Review", "HowTo", "Recipe"}
ORG = {"Organization", "LocalBusiness", "ProfessionalService", "Corporation", "NewsMediaOrganization",
       "MedicalBusiness", "LegalService", "Store", "OnlineStore", "EducationalOrganization", "MedicalOrganization"}


def schema(soup, url="", host=""):
    nos = _jsonld(soup)
    base = url.rstrip("/")
    por_id = {n["@id"]: n for n in nos if n.get("@id") and n.get("name")}

    def _nome(x):  # resolve referência {"@id": ...} dentro do grafo
        if isinstance(x, list) and x:
            return _nome(x[0])
        if isinstance(x, dict):
            return x.get("name") or (por_id.get(x.get("@id")) or {}).get("name")
        return x if isinstance(x, str) else None

    def desta_pagina(n):
        alvo = n.get("mainEntityOfPage")
        alvo = alvo.get("@id") if isinstance(alvo, dict) else alvo
        return any(str(v or "").split("#")[0].rstrip("/") == base for v in (n.get("url"), n.get("@id"), alvo))

    def do_site(n):
        return host and host in str(n.get("url") or n.get("@id") or "")

    # nós da própria página e do próprio site primeiro (schema de terceiros citados não vale como autoria)
    nos.sort(key=lambda n: 0 if desta_pagina(n) else 1 if do_site(n) else 2)
    out = {"tipos": sorted({t for n in nos for t in _tipos(n) if t}), "autor": None, "publicado": None,
           "modificado": None, "revisado_por": None, "same_as": 0, "nota_agregada": None, "org": None,
           "telefone": None, "endereco": False, "faq": 0}
    for n in nos:
        ts = set(_tipos(n))
        if ts & (ARTIGO | {"WebPage", "ProfilePage", "AboutPage"}) and (desta_pagina(n) or len(nos) < 4):
            if n.get("author") and not out["autor"] and ts & ARTIGO:
                out["autor"] = _nome(n["author"])
            out["publicado"] = out["publicado"] or n.get("datePublished")
            out["modificado"] = out["modificado"] or n.get("dateModified")
        if n.get("reviewedBy"):
            out["revisado_por"] = _nome(n["reviewedBy"])
        sa = n.get("sameAs")
        if sa:
            out["same_as"] = max(out["same_as"], len(sa) if isinstance(sa, list) else 1)
        ar = n.get("aggregateRating")
        if isinstance(ar, dict):
            out["nota_agregada"] = {"valor": ar.get("ratingValue"), "n": ar.get("reviewCount") or ar.get("ratingCount")}
        if ts & ORG and (do_site(n) or not host):
            # a organização-mãe (sem parentOrganization) vence o departamento (v0.1.1, calibragem 2026-11-16)
            mae = not n.get("parentOrganization")
            if n.get("name") and (not out["org"] or (mae and not out.get("_org_mae"))):
                out["org"], out["_org_mae"] = n.get("name"), mae
            out["telefone"] = out["telefone"] or n.get("telephone")
            out["endereco"] = out["endereco"] or bool(n.get("address"))
        if "FAQPage" in ts:
            me = n.get("mainEntity")
            out["faq"] = len(me) if isinstance(me, list) else 1
    out.pop("_org_mae", None)
    return out


# ------------------------------------------------------------------ MC e blocos
def _limpar(soup):
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    corpo = soup.body or soup
    total = len(corpo.get_text(" ", strip=True)) or 1
    for t in corpo.find_all(RUIDO_TAGS):
        t.decompose()
    for t in corpo.find_all("button"):  # botão curto é controle; botão longo costuma ser pergunta de FAQ
        if len(t.get_text(" ", strip=True).split()) <= 4:
            t.decompose()
    for t in corpo.find_all("header"):
        if not t.find("h1"):
            t.decompose()
    for t in corpo.find_all(True):
        if t.attrs is None:
            continue
        marca = " ".join(t.get("class") or []) + " " + (t.get("id") or "") + " " + (t.get("role") or "")
        if RE_RUIDO.search(marca) and len(t.get_text(" ", strip=True)) < 0.3 * total and not t.find("h1"):
            t.decompose()
    return corpo


def _raiz(corpo):
    for sel in ("main", "[role=main]"):
        r = corpo.select_one(sel)
        if r and len(r.get_text(" ", strip=True)) > 200:
            return r, sel
    arts = corpo.find_all("article")
    if len(arts) == 1 and len(arts[0].get_text(" ", strip=True)) > 200:
        return arts[0], "article"
    return corpo, "body"


def blocos(raiz):
    """Lista de (tipo, texto) na ordem da página. tipo: h1..h6, li, tr, p."""
    out, atual, chave = [], [], None

    def fecha():
        nonlocal atual, chave
        if atual:
            t = _txt(" ".join(atual))
            if t:
                tipo = chave[1]
                if out and tipo == "tr" and out[-1][0] == "tr" and out[-1][2] == chave[0]:
                    out[-1] = ("tr", out[-1][1] + " | " + t, chave[0])
                else:
                    out.append((tipo, t, chave[0]))
        atual, chave = [], None

    for s in raiz.descendants:
        if not isinstance(s, NavigableString) or not s.strip():
            continue
        p = s.parent
        while p is not None and p is not raiz and (p.name in INLINE or p.name not in BLOCO):
            p = p.parent
        if p is None:
            p = raiz
        nome = p.name if p.name in ("h1", "h2", "h3", "h4", "h5", "h6", "li") else "p"
        ident = id(p)
        if p.name in ("td", "th"):
            tr = p.find_parent("tr")
            nome, ident = "tr", id(tr) if tr else id(p)
        k = (ident, nome)
        if k != chave:
            fecha()
            chave = k
        atual.append(str(s))
    fecha()
    return [(a, b) for a, b, _ in out]


def mc_texto(bl):
    linhas = []
    for tipo, t in bl:
        if tipo[0] == "h" and tipo[1:].isdigit():
            linhas.append("\n" + "#" * int(tipo[1]) + " " + t)
        elif tipo == "li":
            linhas.append("- " + t)
        elif tipo == "tr":
            linhas.append("| " + t)
        else:
            linhas.append(t)
    return "\n".join(linhas).strip()


def enxugar(bl, teto):
    """MC dentro do teto de caracteres: todos os headings ficam; o corpo de cada
    seção é cortado na mesma proporção, com a marca do que saiu."""
    texto = mc_texto(bl)
    if len(texto) <= teto:
        return texto, False
    secoes, atual = [], [None, []]
    for tipo, t in bl:
        if tipo[0] == "h" and tipo[1:].isdigit():
            secoes.append(atual)
            atual = [(tipo, t), []]
        else:
            atual[1].append((tipo, t))
    secoes.append(atual)
    fixo = sum(len(s[0][1]) + 8 for s in secoes if s[0])
    corpo = sum(len(t) + 3 for s in secoes for _, t in s[1]) or 1
    fator = max(0.05, 0.85 * (teto - fixo) / corpo)
    for _ in range(5):
        saida = _montar(secoes, fator)
        if len(saida) <= teto * 1.1:
            break
        fator *= 0.8
    return saida, True


def _montar(secoes, fator):
    linhas = []
    for cab, itens in secoes:
        if cab:
            linhas.append("\n" + "#" * int(cab[0][1]) + " " + cab[1])
        cota = int(sum(len(t) + 3 for _, t in itens) * fator)
        usado = 0
        for i, (tipo, t) in enumerate(itens):
            if usado + len(t) > cota and sum(len(x) for _, x in itens[i:]) - max(cota - usado, 0) > 150:
                resto = sum(len(x) for _, x in itens[i:])
                sobra = cota - usado
                if sobra > 80:
                    linhas.append(t[:sobra].rsplit(" ", 1)[0] + "…")
                    resto -= sobra
                linhas.append("[…+%d car.]" % resto)
                break
            linhas.append(("- " if tipo == "li" else "| " if tipo == "tr" else "") + t)
            usado += len(t)
    return "\n".join(linhas).strip()


# ------------------------------------------------------------------ afirmações
def afirmacoes(bl, n=12):
    cand, visto = [], set()
    for tipo, t in bl:
        if (tipo[0] == "h" and tipo[1:].isdigit()) or tipo == "tr":
            continue
        for f in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý0-9\"“])", t):
            f = _txt(f)
            if len(f.split()) < 6 or len(f) > 400 or f.lower() in visto:
                continue
            peso = 3 * bool(RE_FORTE.search(f)) + 2 * len(RE_NUM.findall(f)[:2]) + bool(RE_ANO.search(f))
            marca = tuple(sorted({m.lower() for m in RE_NUM.findall(f)} | {m.lower() for m in RE_FORTE.findall(f)}))
            if peso >= 2 and f[-1] in ".!?…" and marca not in visto:
                visto.add(marca)
                visto.add(f.lower())
                cand.append((peso, len(cand), f))
    cand.sort(key=lambda x: (-x[0], x[1]))
    return [f if len(f) <= 240 else f[:237] + "…" for _, _, f in cand[:n]]


# ---------------------------------------------------------------------- datas
def _iso(s):
    if not s:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(s))
    return m.group(0) if m else None


def datas(soup, texto, sch):
    pub = _iso(sch["publicado"])
    mod = _iso(sch["modificado"])
    for prop, alvo in (("article:published_time", "pub"), ("article:modified_time", "mod"), ("og:updated_time", "mod")):
        m = soup.find("meta", property=prop)
        if m and m.get("content"):
            if alvo == "pub":
                pub = pub or _iso(m["content"])
            else:
                mod = mod or _iso(m["content"])
    vis = []
    for t in soup.find_all("time"):
        d = _iso(t.get("datetime"))
        if d:
            vis.append(d)
    for d, mes, a in RE_DATA_PT.findall(texto):
        vis.append("%s-%02d-%02d" % (a, N_MES[mes.lower()], int(d)))
    for d, m, a in RE_DATA_NUM.findall(texto):
        if 1 <= int(m) <= 12 and 1 <= int(d) <= 31:
            vis.append("%s-%02d-%02d" % (a, int(m), int(d)))
    vis = sorted(set(vis))
    anos = sorted({int(a) for a in RE_ANO.findall(texto)})
    ref = mod or pub or (vis[-1] if vis else None)
    idade = None
    if ref:
        try:
            idade = (date.today() - datetime.strptime(ref, "%Y-%m-%d").date()).days
        except ValueError:
            pass
    return {"publicado": pub, "modificado": mod, "visiveis": vis[-5:], "n_visiveis": len(vis),
            "ano_max_texto": anos[-1] if anos else None, "idade_dias": idade}


# ------------------------------------------------------------------- principal
def extrair(html, url, status=200, cabecalhos=None, locale="pt-BR", teto=12000, n_afirm=12):
    cab = {k.lower(): v for k, v in (cabecalhos or {}).items()}
    soup = BeautifulSoup(html, PARSER)
    host = urlparse(url).netloc.lower().replace("www.", "")
    texto_total = _txt((soup.body or soup).get_text(" ", strip=True))
    sch = schema(soup, url, host)

    def meta(nome=None, prop=None):
        m = soup.find("meta", attrs={"name": nome}) if nome else soup.find("meta", property=prop)
        return _txt(m.get("content")) if m and m.get("content") else None

    titulo = _txt(soup.title.get_text()) if soup.title else None
    h1 = [_txt(h.get_text(" ")) for h in soup.find_all("h1")]
    can = soup.find("link", rel=lambda v: v and "canonical" in v)

    # links (no HTML inteiro, antes da limpeza)
    lk = {k: False for k in RE_LINK}
    interno = externo = patroc = afil = 0
    dom_ext, fontes = set(), 0
    tel = wa = mailto = False
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        alvo = urljoin(url, href)
        ancora = _txt(a.get_text(" ")).lower()
        if href.startswith("tel:"):
            tel = True
            continue
        if href.startswith("mailto:"):
            mailto = True
            continue
        if "wa.me" in href or "api.whatsapp.com" in href:
            wa = True
        h = urlparse(alvo).netloc.lower().replace("www.", "")
        if not h or h == host or h.endswith("." + host):
            interno += 1
            caminho = urlparse(alvo).path.lower()
            for k, rx in RE_LINK.items():
                if re.search(rx, ancora) or re.search(rx, caminho.replace("-", " ")):
                    lk[k] = True
        else:
            externo += 1
            dom_ext.add(h)
            # política editorial pode morar em domínio irmão (site do autor): vale o link, mesmo externo
            if re.search(RE_LINK["editorial"], ancora) or re.search(RE_LINK["editorial"], urlparse(alvo).path.lower().replace("-", " ")):
                lk["editorial"] = True
            rel = " ".join(a.get("rel") or [])
            if "sponsored" in rel:
                patroc += 1
            if any(x in alvo.lower() for x in AFILIADO):
                afil += 1
            if re.search(r"(\.gov|\.edu|\.jus\.br|doi\.org|\.org\.br|scielo|pubmed|ncbi|who\.int|ibge)", h):
                fontes += 1

    # anúncios e formulários
    fontes_script = " ".join((s.get("src") or "") for s in soup.find_all(["script", "iframe"]))
    redes = sorted({r for r in REDES_ANUNCIO if r in fontes_script.lower()})
    slots = len(soup.select("ins.adsbygoogle, [id^=div-gpt-ad], [class*=ad-slot], [class*=adsbygoogle]"))
    campos = soup.find_all("input")
    sens = sorted({m.group(0).lower() for c in campos
                   for m in [SENSIVEL.search(" ".join([c.get("name") or "", c.get("id") or "", c.get("type") or "",
                                                       c.get("placeholder") or ""]))] if m})
    sobrepos = len(soup.select("[class*=popup], [class*=modal], [class*=interstitial], [class*=overlay]"))
    n_img = soup.find_all("img")
    n_forms = len(soup.find_all("form"))

    # autoria
    autor = sch["autor"] or meta(nome="author")
    if not autor:
        el = soup.select_one("[rel=author], [class*=author-name], [class*=byline], [itemprop=author]")
        if el:
            autor = _txt(el.get_text(" "))[:80] or None
    if not autor:
        m = re.search(r"\b(?:Por|By|Escrito por|Autora?:?)\s+([A-ZÀ-Ý][\wÀ-ÿ]+(?: [A-ZÀ-Ý][\wÀ-ÿ.]+){1,3})", texto_total)
        autor = m.group(1) if m else None
    link_autor = bool(soup.select_one("a[rel=author], a[href*='/autor'], a[href*='/author']"))

    # MC
    corpo = _limpar(BeautifulSoup(html, PARSER))
    raiz, origem = _raiz(corpo)
    bl = blocos(raiz)
    mc = mc_texto(bl)
    pal_mc = len(_palavras(mc))
    pal_total = len(_palavras(texto_total)) or 1
    heads = [(t, x) for t, x in bl if t[0] == "h" and t[1:].isdigit()]
    intro = 0
    for t, x in bl:
        if t in ("h2", "h3"):
            break
        if t == "p":
            intro += len(x.split())
    frases = [f.lower() for _, t in bl for f in re.split(r"(?<=[.!?])\s+", t) if len(f.split()) >= 8]
    rep = round(1 - len(set(frases)) / len(frases), 3) if frases else 0

    lg = idioma(mc or texto_total)
    alvo = locale.split("-")[0].lower()
    tk_t = {w.lower() for w in _palavras(titulo or "") if len(w) > 3}
    mc_low = mc.lower()
    cobertura = round(sum(1 for w in tk_t if w in mc_low) / len(tk_t), 2) if tk_t else None
    ymyl = {k: len(re.findall(rx, mc_low)) for k, rx in YMYL.items()}
    ymyl_d = {k: round(1000 * v / max(pal_mc, 1), 1) for k, v in ymyl.items()}

    emails = sorted({e.lower() for e in RE_EMAIL.findall(texto_total) if not e.lower().endswith((".png", ".jpg", ".webp"))})
    fatos = {
        "url": url, "dominio": host, "status": status, "https": url.lower().startswith("https"),
        "cache": {"cf": cab.get("cf-cache-status"), "age": cab.get("age")},
        "titulo": titulo, "meta_desc": meta(nome="description"), "h1": h1[:3], "n_h1": len(h1),
        "canonical": can.get("href") if can else None, "robots": meta(nome="robots") or cab.get("x-robots-tag"),
        "lang_attr": (soup.html.get("lang") if soup.html else None), "og_type": meta(prop="og:type"),
        "idioma": lg, "idioma_ok": (lg["lang"] == alvo) if lg["lang"] else None, "locale": locale,
        "palavras_mc": pal_mc, "palavras_total": pal_total, "mc_ratio": round(pal_mc / pal_total, 2),
        "mc_origem": origem, "headings": len(heads), "intro_palavras": intro, "frases_repetidas": rep,
        "tabelas": len(soup.find_all("table")), "imagens": len(n_img),
        "imagens_sem_alt": sum(1 for i in n_img if not (i.get("alt") or "").strip()),
        "links": {"internos": interno, "externos": externo, "dominios_ext": len(dom_ext), "fontes_fortes": fontes,
                  "patrocinados": patroc, "afiliados": afil},
        "resp": {**lk, "email": bool(emails) or mailto, "telefone": tel or bool(sch["telefone"]) or bool(RE_FONE.search(texto_total)),
                 "whatsapp": wa, "cep": bool(RE_CEP.search(texto_total)), "cnpj": bool(RE_CNPJ.search(texto_total)),
                 "endereco_schema": sch["endereco"],
                 "conselho": bool(RE_CONSELHO.search(texto_total))},
        "autor": autor, "link_autor": link_autor,
        "datas": datas(soup, texto_total, sch),
        "schema": {k: sch[k] for k in ("tipos", "org", "same_as", "nota_agregada", "revisado_por", "faq")},
        "anuncios": {"redes": redes, "slots": slots, "divulgacao": bool(RE_DIVULGA.search(texto_total)),
                     "sobreposicoes": sobrepos},
        "forms": {"n": n_forms, "sensiveis": sens},
        "marcas": {"ia": bool(RE_IA.search(texto_total)), "paywall": bool(RE_PAYWALL.search(texto_total)),
                   "erro": status >= 400 or (pal_mc < 150 and bool(RE_ERRO.search(texto_total))),
                   "bot": pal_total < 120 and bool(RE_BOT.search(texto_total)),
                   "isca_titulo": bool(RE_ISCA.search(titulo or "")) or bool(titulo and titulo.isupper() and len(titulo) > 20),
                   "comentarios": bool(re.search(r"(comentários|comments|avaliações de clientes|depoimentos)", texto_total, re.I))},
        "titulo_cobertura": cobertura,
        "ymyl_por_mil": ymyl_d,
        "js_dependente": pal_total < 80 and len(soup.find_all("script")) > 5,
    }
    ficha_mc, cortado = enxugar(bl, teto)
    fatos["mc_cortado"] = cortado
    return fatos, bl, ficha_mc, afirmacoes(bl, n_afirm)
