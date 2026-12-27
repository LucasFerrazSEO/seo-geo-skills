# -*- coding: utf-8 -*-
"""qr_regras.py — as regras que transformam fatos + respostas do rubric em nota.

Escala ordinal das QRG (não há pontos): um gatilho de Lowest basta. Cada regra
cita a seção de origem. O que é escolha desta skill, e não texto das QRG, está
marcado "modelo próprio" e aparece assim no relatório.
"""
import hashlib
import re
from urllib.parse import urlparse

import qr_rubric as R

PQ = ["Lowest", "Lowest+", "Low", "Low+", "Medium", "Medium+", "High", "High+", "Highest"]
NM = ["Fails to Meet", "Slightly Meets", "Moderately Meets", "Highly Meets", "Fully Meets"]
REPUTACAO = ["muito-negativa", "negativa", "mista", "sem-informacao", "positiva", "muito-positiva"]
AVISO = ("Nota de aderência às Search Quality Rater Guidelines (versão de 11/09/2025). O Google afirma que a nota "
         "dos avaliadores não é sinal direto de ranking; este relatório não prevê posição.")


# ------------------------------------------------------ semelhança entre páginas
def esboco(texto, k=128):
    p = re.findall(r"[a-zà-ÿ0-9]+", texto.lower())
    hs = {int(hashlib.md5(" ".join(p[i:i + 5]).encode("utf-8")).hexdigest()[:12], 16) for i in range(max(len(p) - 4, 0))}
    return sorted(hs)[:k]


def quase_iguais(esbocos, corte=0.6, k=128):
    """id -> {'com': id da página mais parecida, 'j': Jaccard estimado} quando j >= corte."""
    out, ids = {}, [i for i, s in esbocos.items() if s and len(s) >= 40]
    conj = {i: set(esbocos[i]) for i in ids}
    for n, a in enumerate(ids):
        for b in ids[n + 1:]:
            uni = sorted(conj[a] | conj[b])[:k]
            j = sum(1 for h in uni if h in conj[a] and h in conj[b]) / len(uni)
            if j >= corte:
                for x, y in ((a, b), (b, a)):
                    if j > out.get(x, {}).get("j", 0):
                        out[x] = {"com": y, "j": round(j, 2)}
    return out


# ------------------------------------------------------------ pré-nota por código
def pre_nota(f, dup=None):
    al, risco = [], 0

    def soma(n, txt):
        nonlocal risco
        risco += n
        al.append(txt)

    m, r = f["marcas"], f["resp"]
    if f["status"] >= 400 or m["erro"] or m["bot"] or f["js_dependente"]:
        return {"risco": 9, "rotulo": "ilegível", "alertas": ["página não legível por requisição simples (erro, bloqueio ou conteúdo só por JavaScript)"]}
    if f["idioma_ok"] is False and f["idioma"]["lang"] != "en":
        soma(3, "idioma do MC fora do locale (15.4)")
    if f["palavras_mc"] < 150:
        soma(2, "MC com menos de 150 palavras (4.6.1, 9.2)")
    elif f["palavras_mc"] < 300:
        soma(1, "MC curto")
    if f["mc_ratio"] < 0.35:
        soma(1, "MC é a menor parte do texto da página (2.4)")
    if not (r["sobre"] or r["contato"]):
        soma(2, "sem link de Sobre nem de Contato (2.5.3)")
    if not (r["email"] or r["telefone"] or r["whatsapp"]):
        soma(1, "sem e-mail nem telefone (2.5.3)")
    tema = max(f["ymyl_por_mil"].values() or [0])
    if tema >= 8 and not f["autor"]:
        soma(2, "vocabulário de tema sensível e nenhum autor identificado (2.5.2, 5.5)")
    if m["ia"]:
        soma(3, "resíduo de texto de IA sem revisão (4.6.7)")
    if m["isca_titulo"]:
        soma(2, "título com padrão de isca (5.2)")
    if m["paywall"]:
        soma(1, "marcador de paywall ou login")
    if f["forms"]["sensiveis"] and not f["https"]:
        soma(3, "pede dado sensível sem HTTPS (4.5.5)")
    if len(f["anuncios"]["redes"]) >= 3 or f["anuncios"]["slots"] >= 6:
        soma(1, "muitos anúncios: conferir a página renderizada (5.3)")
    if (f["links"]["afiliados"] or f["links"]["patrocinados"]) and not f["anuncios"]["divulgacao"]:
        soma(2, "link de afiliado ou patrocinado sem aviso visível (4.5.3)")
    if f["titulo_cobertura"] is not None and f["titulo_cobertura"] < 0.5:
        soma(1, "título pouco coberto pelo texto (2.4.1)")
    if f["frases_repetidas"] > 0.15:
        soma(1, "frases repetidas dentro da página")
    if f["intro_palavras"] > 400:
        soma(1, "mais de 400 palavras corridas antes do primeiro subtítulo: possível enchimento (5.2.2)")
    if (f["datas"]["idade_dias"] or 0) > 730:
        soma(1, "sem data de atualização há mais de 2 anos")
    if dup:
        soma(3 if dup["j"] >= 0.8 else 2, "texto %d%% igual ao da página %s (4.6.5)" % (round(100 * dup["j"]), dup["com"]))
    rot = "sem alerta" if risco == 0 else "risco baixo" if risco <= 2 else "risco médio" if risco <= 4 else "risco alto"
    return {"risco": risco, "rotulo": rot, "alertas": al}


# ------------------------------------------------------------------------ nota
def notar(f, resp, rep=None, dup=None, afirm=None, query=None):
    r = {k: v[0] for k, v in resp["r"].items()}
    firme = {k: v[1] for k, v in resp["r"].items()}
    fl, af = resp.get("fl", {}), resp.get("af", [])
    pre = pre_nota(f, dup)
    ym, tp = r["ym"], r["tp"]
    nivel_rep = (rep or {}).get("nivel")
    lowest, low, susp, forcas, conf, regras = [], [], [], [], [], []
    saida = {"url": f["url"], "pre": pre, "ymyl": ["não YMYL", "pode ser YMYL", "YMYL claro"][ym],
             "tipo": R.TIPOS[tp], "reputacao": nivel_rep or "não pesquisada", "aviso": AVISO}

    # 0. sem nota (15.x; limite da ferramenta para página que não se lê)
    sem = None
    if pre["rotulo"] == "ilegível" or tp == "err" and f["palavras_mc"] < 80:
        sem = "página não legível: sem nota (rodar de novo com o DOM exportado do navegador, --html)"
    elif f["idioma_ok"] is False and f["idioma"]["lang"] != "en":
        sem = "MC em idioma fora do locale %s: flag Foreign Language, sem nota de PQ (15.4)" % f["locale"]
    elif fl.get("por"):
        sem = "flag Porn: sem nota de PQ (10.1, 15.1)"
    elif f["marcas"]["paywall"] and f["palavras_mc"] < 200:
        sem = "MC atrás de assinatura ou login: sem nota de PQ (10.1)"

    # 1. gatilhos de Lowest (4.0 a 4.6)
    if r["pr"] == 0:
        lowest.append("propósito nocivo (4.0)")
    if r["pr"] == 2 and firme["pr"]:
        lowest.append("página feita para o dono, quase sem tentar ajudar o visitante (4.0)")
    for c, ok in fl.items():
        rot, efeito, sec = R.FLAGS[c]
        if efeito == "lowest":
            (lowest if ok else susp).append("%s (%s)" % (rot, sec))
        elif efeito == "low":
            (low if ok else susp).append("%s (%s)" % (rot, sec))
    if r["tr"] == 0 and firme["tr"]:
        lowest.append("confiança no nível mais baixo (4.5.2)")
    if r["ef"] == 0 and r["or"] == 0:
        lowest.append("MC quase sem esforço, originalidade ou valor acrescentado (4.6.6)")
    if r["wi"] == 0 and (ym >= 1 or tp == "loj"):
        lowest.append("nenhuma informação sobre quem responde pelo site em página que exige confiança (4.5.1)")
    if r["an"] == 0:
        lowest.append("MC bloqueado por anúncio ou conteúdo suplementar (4.5.4)")
    if r["ti"] == 0:
        lowest.append("título muito enganoso (4.5.3)")
    if ym == 2 and r["es"] == 0 and r["xp"] == 0:
        lowest.append("página de tema YMYL claro sem nenhuma expertise ou experiência (4.5.2)")
    if nivel_rep == "muito-negativa":
        lowest.append("reputação muito negativa (4.5.2)")
    if f["forms"]["sensiveis"] and not f["https"]:
        susp.append("pede dado sensível sem HTTPS (4.5.5)")
    if f["marcas"]["ia"]:
        susp.append("resíduo de IA sem revisão no texto (4.6.7)")
    if dup and dup["j"] >= 0.8:
        susp.append("texto %d%% igual ao da página %s do mesmo site (4.6.5)" % (round(100 * dup["j"]), dup["com"]))

    # 2. atributos de Low (5.0 a 5.6)
    mc = sorted([r["ef"], r["or"], r["ha"]])[1]
    if mc <= 1:
        low.append("MC de baixa qualidade: esforço, originalidade ou habilidade baixos (5.2)")
    if r["ob"] <= 1:
        low.append("a página cumpre mal o próprio propósito (5.0)")
    informativa = tp in ("art", "not", "ref") or ym >= 1
    falsas = sum(1 for x in af if x == 2)
    duvidas = sum(1 for x in af if x == 1)
    if informativa and (r["ex"] == 0 or falsas >= 3):
        lowest.append("inexatidões múltiplas ou significativas em página informativa (4.5)")
    elif informativa and (r["ex"] == 1 or falsas):
        low.append("inexatidão leve em página informativa (5.2)")
    elif falsas:
        susp.append("%d afirmação provavelmente falsa ou vencida" % falsas)
    if duvidas >= 3:
        susp.append("%d afirmações sem como conferir que podem desinformar (5.6)" % duvidas)
    sem_eeat = r["tr"] == 1 or max(r["xp"], r["es"]) <= 1
    if sem_eeat:
        low.append("E-E-A-T inadequado para o tema ou o propósito (5.1)")
    if r["ti"] == 1:
        low.append("título exagerado ou um pouco enganoso (5.2)")
    if r["an"] == 1:
        low.append("anúncio ou conteúdo suplementar distrai do MC (5.3)")
    if r["wi"] == 1:
        (low if (ym >= 1 or tp in ("loj", "not")) else susp).append(
            "informação insatisfatória sobre o site ou o criador para o propósito da página (5.5)")
    if r["cr"] == 0 and ym >= 1 and tp in ("art", "not", "ref"):
        low.append("conteúdo de tema sensível sem criador identificável (5.5)")
    if nivel_rep == "negativa":
        low.append("reputação levemente negativa (5.4)")

    # 3. critérios de High e Highest (7.0, 8.0)
    alto_mc = mc >= 3 and r["ob"] >= 3
    alto_eeat = r["tr"] >= 3 and max(r["xp"], r["es"], r["au"]) >= 3
    alto_rep = nivel_rep in ("positiva", "muito-positiva")
    if alto_mc:
        forcas.append("MC com esforço, originalidade e habilidade altos, que cumpre bem o propósito (7.1)")
    if alto_eeat:
        forcas.append("E-E-A-T alto para o tema (7.3)")
    if alto_rep:
        forcas.append("reputação %s em fontes independentes (7.2)" % nivel_rep.replace("-", " "))
    base_ok = r["pr"] == 3 and r["ti"] == 2 and r["an"] == 2 and r["wi"] >= 2
    if ym == 2:  # YMYL claro: padrão muito alto (2.3, 3.4.1)
        base_ok = base_ok and r["tr"] >= 3 and r["ex"] >= 3
    n_alto = sum([alto_mc, alto_eeat, alto_rep])
    muito = [mc == 4 and r["ob"] == 4, r["tr"] == 4 and max(r["xp"], r["es"], r["au"]) == 4, nivel_rep == "muito-positiva"]

    # 4. decisão, na ordem de precedência
    if lowest:
        i = 0
        regras.append("gatilho de Lowest: basta um (4.0)")
    elif low:
        i = 2
        if len(low) == 1 and n_alto and not sem_eeat:
            i = 4
            regras.append("página mista: um sinal leve de Low ao lado de critério de High fica em Medium (6.1); revisar à mão")
        elif sem_eeat:
            regras.append("E-E-A-T inadequado dá Low e nada compensa (5.1)")
        else:
            regras.append("um atributo de Low basta para Low (5.0)")
    elif base_ok and n_alto:
        i = 6 if n_alto == 1 else 7
        regras.append("critérios de High atendidos: %d de 3 (7.0)" % n_alto)
        if any(muito) and n_alto >= 2 and not susp:
            i = 8
            regras.append("um critério em nível muito alto e os demais altos: Highest (8.0)")
    else:
        i = 5 if n_alto else 4
        regras.append("sem problema firme e sem os critérios de High completos: faixa Medium (6.0)")

    # 5. tetos por leitura não confirmada (modelo próprio, espelha a ferramenta de referência)
    if not lowest:
        if len(susp) >= 2 and i > 5:
            i = 5
            regras.append("duas ou mais suspeitas não confirmadas seguram em Medium+ (modelo próprio)")
        elif len(susp) == 1 and i > 6:
            i = 6
            regras.append("uma suspeita não confirmada segura em High (modelo próprio)")
        if tp == "ref" and i >= 6 and not f["links"]["externos"]:
            i = 5
            regras.append("página de referência sem nenhuma fonte externa não chega a High (9.1)")
        if f["palavras_mc"] < 80 and tp in ("art", "not", "ref") and i > 4:
            i = 4
            regras.append("MC muito curto para página informativa: conferir se cumpre o propósito (4.6.1)")
    for k in ("tr", "ym", "ef", "or", "ha", "ob", "ex"):
        if not firme.get(k, True):
            conf.append("leitura não firme em %s" % R.ESCALAS[k][0])
    if not nivel_rep:
        conf.append("reputação não pesquisada: é passo obrigatório (3.3); a nota é provisória e pode subir ou cair")
    conf.append("layout, anúncios e intersticiais foram lidos pelo HTML; ver a página renderizada sem bloqueador (0.4)")

    saida.update(pq="sem nota" if sem else PQ[i], pq_indice=None if sem else i, sem_nota=sem,
                 motivos=([sem] if sem else []) + lowest + low, suspeitas=susp, forcas=forcas, confirmar=conf,
                 regras=regras, respostas=resp, afirmacoes=[{"t": t, "v": v} for t, v in zip(afirm or [], af)])

    # 6. Needs Met (parte 3), só com query
    if query and "nm" in r:
        n, mot = r["nm"], []
        if sem and "Foreign" in sem:
            n = 0
            mot.append("página com flag Foreign Language: Fails to Meet na maioria dos casos (15.4.2)")
        if not sem and i <= 1 and r["in"] != "w" and n > 0:
            n = 0
            mot.append("PQ tão baixa que a página é inútil para a query (14.0)")
        if n == 4 and r["in"] not in ("w", "ks"):
            n = 3
            mot.append("Fully Meets só cabe em navegação clara ou fato simples conferido (13.2)")
        if n >= 3 and (r["tr"] <= 1 or r["ex"] <= 1 or fl.get("aba")):
            n = 2
            mot.append("página não confiável, inexata ou desatualizada não chega a Highly Meets (14.0)")
        if n >= 3 and ym >= 1 and falsas:
            n = 2
            mot.append("exatidão não confirmada em tema sensível (13.3)")
        if r["ti"] == 0 and n > 1:
            n = 1
            mot.append("título muito enganoso: teto Slightly Meets (13.5)")
        if r.get("fr") == 1 and r.get("at") == 0 and n > 1:
            n = 1
            mot.append("a query pede conteúdo recente e a página não é atual (18.0)")
        if f["idioma"]["lang"] == "en" and not f["locale"].lower().startswith("en") and n > 1:
            mot.append("página em inglês para locale %s: confirmar se o usuário espera inglês (23.0)" % f["locale"])
        saida.update(nm=NM[n], nm_indice=n, nm_motivos=mot, intencao=R.INTENCOES[r["in"]], query=query)
    return saida


# -------------------------------------------------------------------- relatórios
def buscas_reputacao(f):
    d = f["dominio"]
    marca = f["schema"]["org"] or d.split(".")[0]
    b = ['"%s" -site:%s' % (marca, d), '"%s" avaliações -site:%s' % (marca, d), '"%s" reclamações -site:%s' % (marca, d),
         '"%s" -site:%s' % (d, d), '"%s" site:reclameaqui.com.br' % marca]
    if f["autor"]:
        b.append('"%s" -site:%s' % (f["autor"], d))
    return b


def relatorio_md(f, n):
    L = ["# Quality Rater: %s" % f["url"], "", "Coleta: %s | locale %s | %s | %s" % (f.get("coletado"), f["locale"], n["tipo"], n["ymyl"]), "",
         "**Page Quality: %s**%s" % (n["pq"], ("  |  **Needs Met: %s** para \"%s\" (%s)" % (n["nm"], n["query"], n["intencao"])) if n.get("nm") else ""),
         "", "Reputação: %s" % n["reputacao"], ""]

    def bloco(titulo, itens):
        if itens:
            L.append("## " + titulo)
            L.extend("- " + x for x in itens)
            L.append("")

    bloco("Por que esta nota", n["motivos"] + n["regras"])
    bloco("Needs Met: ajustes pelas regras", n.get("nm_motivos"))
    bloco("Forças", n["forcas"])
    bloco("Suspeitas não confirmadas (seguram a nota)", n["suspeitas"])
    bloco("Alertas do código", n["pre"]["alertas"])
    bloco("Confirmar à mão", n["confirmar"])
    L += ["## Respostas do rubric", "", "| Critério | Nível | Firme | Seção QRG |", "|---|---|---|---|"]
    for k, (v, ok) in n["respostas"]["r"].items():
        if k in R.ESCALAS:
            L.append("| %s | %s de %d | %s | %s |" % (R.ESCALAS[k][0], v, R.ESCALAS[k][1], "sim" if ok else "não", R.ESCALAS[k][2]))
    for c, ok in n["respostas"]["fl"].items():
        L.append("| flag: %s | marcada | %s | %s |" % (R.FLAGS[c][0], "sim" if ok else "não", R.FLAGS[c][2]))
    if n["respostas"].get("nota"):
        L += ["", "Notas do julgamento: " + n["respostas"]["nota"]]
    if n["afirmacoes"]:
        L += ["", "## Afirmações conferidas uma a uma", "", "| Afirmação | Leitura |", "|---|---|"]
        rot = ["sustentada ou plausível", "sem como conferir, pode desinformar", "provavelmente falsa ou vencida"]
        L += ["| %s | %s |" % (a["t"].replace("|", "/"), rot[a["v"]]) for a in sorted(n["afirmacoes"], key=lambda a: -a["v"])]
    r, d = f["resp"], f["datas"]
    L += ["", "## Fatos medidos por código", "", "| Sinal | Valor |", "|---|---|",
          "| Status, HTTPS, cache | %s, %s, %s age %s |" % (f["status"], "sim" if f["https"] else "não", f["cache"]["cf"], f["cache"]["age"]),
          "| Palavras do MC e parcela do texto | %d, %d%% |" % (f["palavras_mc"], round(100 * f["mc_ratio"])),
          "| Idioma do MC | %s |" % f["idioma"]["lang"],
          "| Sobre, Contato, Privacidade, Termos, Editorial | %s |" % ", ".join("sim" if r[k] else "não" for k in ("sobre", "contato", "privacidade", "termos", "editorial")),
          "| E-mail, telefone, WhatsApp, CNPJ, endereço | %s |" % ", ".join("sim" if r[k] else "não" for k in ("email", "telefone", "whatsapp", "cnpj", "endereco_schema")),
          "| Autor | %s%s |" % (f["autor"] or "não encontrado", " (com página de autor)" if f["link_autor"] else ""),
          "| Publicado, modificado | %s, %s |" % (d["publicado"] or "n/d", d["modificado"] or "n/d"),
          "| Links externos, domínios, fontes fortes | %d, %d, %d |" % (f["links"]["externos"], f["links"]["dominios_ext"], f["links"]["fontes_fortes"]),
          "| Redes de anúncio, slots, afiliados | %d, %d, %d |" % (len(f["anuncios"]["redes"]), f["anuncios"]["slots"], f["links"]["afiliados"]),
          "", "## Pesquisa de reputação (3.3.3): buscas a rodar", ""]
    L += ["- `%s`" % b for b in buscas_reputacao(f)]
    L += ["", n["aviso"], ""]
    return "\n".join(L)


def relatorio_site(linhas, rep, idx):
    julg = [(i, f, n) for i, f, n in linhas if n]
    dist = {}
    for _, _, n in julg:
        dist[n["pq"]] = dist.get(n["pq"], 0) + 1
    ordem = [p for p in PQ + ["sem nota"] if p in dist]
    dom = urlparse(linhas[0][1]["url"]).netloc if linhas else ""
    L = ["# Quality Rater: site %s" % dom, "",
         "Páginas coletadas: %d | julgadas pelo rubric: %d | reputação: %s" % (len(linhas), len(julg), (rep or {}).get("nivel", "não pesquisada")), "",
         "## Distribuição de Page Quality (páginas julgadas)", "", "| Nota | Páginas |", "|---|---|"]
    L += ["| %s | %d |" % (p, dist[p]) for p in ordem]
    L += ["", "## Páginas julgadas, da pior para a melhor", "", "| id | PQ | URL | Motivo principal |", "|---|---|---|---|"]
    for i, f, n in sorted(julg, key=lambda x: (x[2]["pq_indice"] is None, x[2]["pq_indice"] or 0)):
        mot = (n["motivos"] or n["suspeitas"] or n["regras"] or [""])[0]
        L.append("| %d | %s | %s | %s |" % (i, n["pq"], f["url"], mot))
    cont = {}
    for _, f, _ in linhas:
        for a in pre_nota(f)["alertas"]:
            a = re.sub(r"\d+% igual ao da página \d+", "quase igual a outra página", a)
            cont[a] = cont.get(a, 0) + 1
    L += ["", "## Alertas do código em todo o site", "", "| Alerta | Páginas |", "|---|---|"]
    L += ["| %s | %d |" % (a, c) for a, c in sorted(cont.items(), key=lambda x: -x[1])]
    L += ["", AVISO, ""]
    resumo = "%d páginas | %d julgadas | %s" % (len(linhas), len(julg), ", ".join("%s %d" % (p, dist[p]) for p in ordem) or "nenhuma nota ainda")
    return "\n".join(L), resumo
