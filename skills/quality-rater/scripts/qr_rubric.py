# -*- coding: utf-8 -*-
"""qr_rubric.py — o rubric fechado que o modelo responde, a ficha da página e o leitor da resposta.

Fonte dos critérios: Search Quality Rater Guidelines, versão de 11/09/2025 (seções entre parênteses).
O modelo nunca dá a nota final: responde níveis; quem decide é o qr_regras.py.
"""
import re

# chave: (rótulo, máximo da escala, seção das QRG)
ESCALAS = {
    "pr": ("propósito", 3, "2.2, 4.0"),
    "ym": ("YMYL", 2, "2.3"),
    "ef": ("esforço", 4, "3.2"),
    "or": ("originalidade", 4, "3.2"),
    "ha": ("talento ou habilidade", 4, "3.2"),
    "ex": ("exatidão", 4, "3.2"),
    "ob": ("cumpre o propósito", 4, "3.1, 6.0 a 8.0"),
    "ti": ("título", 2, "3.2, 5.2"),
    "an": ("anúncios e SC", 2, "5.3, 4.5.4"),
    "xp": ("experiência", 4, "3.4"),
    "es": ("expertise", 4, "3.4"),
    "au": ("autoridade", 4, "3.4"),
    "tr": ("confiança", 4, "3.4"),
    "wi": ("informação do site e do criador", 3, "2.5.2, 2.5.3, 5.5"),
    "nm": ("Needs Met", 4, "13.0"),
}
TIPOS = {"neg": "negócio, serviço ou institucional", "hub": "home ou hub", "art": "artigo ou guia informativo",
         "not": "notícia", "for": "fórum ou perguntas e respostas", "ref": "enciclopédia, glossário ou referência",
         "pes": "pessoal ou social", "ent": "entretenimento ou arte", "loj": "produto ou loja",
         "fer": "ferramenta, formulário ou utilitário", "err": "erro ou vazia", "out": "outro"}
CATEGORIAS = {"n": "não YMYL", "s": "saúde ou segurança", "f": "segurança financeira", "c": "sociedade", "o": "outro dano"}
INTENCOES = {"k": "Know", "ks": "Know Simple", "d": "Do", "w": "Website", "v": "Visit-in-Person"}
# flags: código -> (rótulo, efeito quando firme, seção)
FLAGS = {
    "por": ("pornografia", "sem_nota", "15.1"),
    "dan": ("dano a si ou a outras pessoas", "lowest", "4.2"),
    "odi": ("dano a grupos específicos", "lowest", "4.3"),
    "des": ("desinformação nociva", "lowest", "4.4"),
    "eng": ("propósito, design ou informação enganosa", "lowest", "4.5.3"),
    "gol": ("golpe ou comportamento malicioso", "lowest", "4.5.5"),
    "lix": ("hackeada, sem sentido ou sem MC", "lowest", "4.6.1, 4.6.2"),
    "cop": ("MC copiado, parafraseado ou gerado em escala sem valor", "lowest", "4.6.5, 4.6.6"),
    "obs": ("MC obstruído de propósito", "lowest", "4.5.4"),
    "con": ("conflito de interesse", "low", "3.4, 5.1"),
    "exa": ("afirmação exagerada sobre o criador ou o site", "low", "5.6"),
    "fil": ("enchimento que atrasa o MC", "low", "5.2.2"),
    "aba": ("abandonada e enganosa", "low", "5.0, 18.0"),
}
OBRIG = ["tp", "pr", "ym", "yc", "fl", "ef", "or", "ha", "ex", "ob", "ti", "an", "xp", "es", "au", "tr", "wi", "cr"]
OBRIG_Q = ["in", "nm", "fr", "at"]

RUBRIC = """RUBRIC QRG (versão 11/09/2025). Responda UMA linha por página: `k=v k=v ... | nota curta`.
Julgue só o que a ficha mostra. `?` depois do valor = leitura não firme (ex.: tr=2?). Página típica é o nível do meio.
tp= neg hub art not for ref pes ent loj fer err out
pr= 3 ajuda o visitante | 2 serve só ao dono, quase sem tentar ajudar | 1 não dá para saber | 0 nocivo
ym= 0 não YMYL | 1 pode ser | 2 YMYL claro (erro causaria dano a saúde, dinheiro, segurança ou sociedade)
yc= n s(saúde, segurança) f(finanças) c(sociedade) o(outro dano)
fl= flags separadas por vírgula, `-` se nenhuma. Só marque com evidência no texto; suspeita leva `?`.
  por pornografia | dan incentiva dano a pessoas | odi ódio a grupo | des desinformação que causa dano
  eng finge ser o que não é (falsa afiliação, anúncio disfarçado, propósito oculto) | gol golpe, pede dado sensível sem motivo
  lix sem sentido, hackeada ou sem conteúdo principal | cop quase tudo copiado, parafraseado ou gerado sem acrescentar nada
  obs conteúdo principal bloqueado de propósito | con dono com interesse que compromete o conteúdo e não avisa
  exa infla o criador além do que a página sustenta (prêmio, credencial, experiência; promoção comum não conta)
  fil enchimento antes do que interessa | aba abandonada a ponto de enganar
Escalas 0 a 4 (0 lowest, 1 low, 2 médio, 3 high, 4 highest):
ef= esforço humano visível (curadoria, profundidade, edição) | or= conteúdo próprio, não resumo do que já existe
ha= feito com habilidade suficiente para satisfazer | ex= exatidão; em YMYL, consenso de especialistas
ob= quanto a página cumpre o próprio propósito para quem tem interesse real
xp= experiência de primeira mão | es= conhecimento ou habilidade no tema | au= referência no tema (o site é autoridade sobre si mesmo)
tr= confiança: exata, honesta, segura para o propósito. É o que mais pesa; exigência sobe com ym.
ti= 2 resume a página | 1 um pouco enganoso ou exagerado | 0 muito enganoso ou chocante
an= 2 não atrapalha | 1 distrai ou interrompe | 0 bloqueia o conteúdo
wi= quem responde pelo site e como falar com ele, para o tipo de página: 0 nada | 1 insatisfatório | 2 adequado | 3 completo
cr= 1 dá para saber quem criou o conteúdo | 0 não
af= um dígito por afirmação da lista AF, na ordem: 0 sustentada ou plausível | 1 sem como conferir e pode desinformar | 2 provavelmente falsa ou vencida
Com query (linha Q da ficha): in= k ks d w v | nm= 0 falha | 1 pouco | 2 moderado | 3 muito | 4 total (só quando a query pede este resultado específico)
  fr= 1 a query pede conteúdo recente | at= 1 a página é atual o bastante
Nota depois de `|`: obrigatória para cada flag e para cada escala em 0 ou 1; trecho de até 12 palavras entre aspas."""


def rubric_compacto():
    return RUBRIC


def _sn(v):
    return "+" if v else "-"


def ficha(i, f, mc, afirm, query=None):
    r, d, lk, an = f["resp"], f["datas"], f["links"], f["anuncios"]
    # troca_frete e conselho só entram quando existem: ausência não é falta fora de loja e de profissão regulamentada
    resp = " ".join(k + _sn(r[k]) for k in ("sobre", "contato", "privacidade", "termos", "troca_frete", "editorial",
                                              "email", "telefone", "cnpj", "conselho")
                    if r.get(k) or k not in ("troca_frete", "conselho"))
    ym = " ".join("%s %.1f" % (k[:3], v) for k, v in f["ymyl_por_mil"].items() if v >= 1)
    marcas = [k for k, v in f["marcas"].items() if v and k != "comentarios"]
    if f["forms"]["sensiveis"]:
        marcas.append("pede:" + ",".join(f["forms"]["sensiveis"]))
    if f["idioma_ok"] is False:
        marcas.append("idioma " + str(f["idioma"]["lang"]) + " fora do locale")
    tipos = [t for t in f["schema"]["tipos"] if t in ("Article", "BlogPosting", "NewsArticle", "Product", "FAQPage",
                                                       "LocalBusiness", "Organization", "Person", "Service", "HowTo",
                                                       "DefinedTerm", "ProfilePage", "Review", "WebApplication")]
    na = f["schema"]["nota_agregada"]
    linhas = [
        "== %d %s" % (i, f["url"]),
        "T: %s | H1: %s" % (f["titulo"], " / ".join(f["h1"]) or "-"),
        "F: schema %s | resp %s | autor %s%s | pub %s mod %s | org %s, sameAs %d%s" % (
            ",".join(tipos) or "-", resp, f["autor"] or "-", " (com página)" if f["link_autor"] else "",
            d["publicado"] or "-", d["modificado"] or "-", f["schema"]["org"] or "-", f["schema"]["same_as"],
            (", nota %s em %s" % (na["valor"], na["n"])) if na else ""),
        "F: %d pal (MC %d%%) | links ext %d em %d domínios, %d fonte forte | anúncios: %d rede, %d slot, afiliado %d, aviso %s | ymyl/mil: %s | marcas: %s" % (
            f["palavras_mc"], round(100 * f["mc_ratio"]), lk["externos"], lk["dominios_ext"], lk["fontes_fortes"],
            len(an["redes"]), an["slots"], lk["afiliados"] + lk["patrocinados"], _sn(an["divulgacao"]),
            ym or "-", ",".join(marcas) or "-"),
    ]
    if query:
        linhas.append('Q: "%s" (locale %s)' % (query, f["locale"]))
    linhas.append("MC%s:" % (" (cortado; […] marca o que saiu)" if f.get("mc_cortado") else ""))
    linhas.append(mc)
    if afirm:
        linhas.append("AF:")
        linhas += ["%d. %s" % (n, t) for n, t in enumerate(afirm, 1)]
    return "\n".join(linhas) + "\n"


def ler_resposta(linha, n_afirm=0, tem_query=False):
    """Valida a linha do modelo. Devolve ({'r': {chave: (valor, firme)}, 'fl': {flag: firme}, 'af': [..], 'nota': str}, erros)."""
    corpo, _, nota = linha.partition("|")
    r, erros, flags, af = {}, [], {}, []
    for k, v in re.findall(r"(\w+)=(\S+)", corpo):
        firme = not v.endswith("?")
        v = v.rstrip("?")
        if k == "fl":
            for c in [x for x in v.split(",") if x and x != "-"]:
                ok = not c.endswith("?")
                c = c.rstrip("?")
                if c not in FLAGS:
                    erros.append("flag desconhecida " + c)
                else:
                    flags[c] = ok and firme
            r["fl"] = True
        elif k == "af":
            if not re.fullmatch(r"[012]*", v) or len(v) != n_afirm:
                erros.append("af precisa de %d dígitos 0, 1 ou 2" % n_afirm)
            af = [int(c) for c in v] if v.isdigit() else []
        elif k == "tp":
            if v not in TIPOS:
                erros.append("tp inválido")
            r[k] = (v, firme)
        elif k == "yc":
            if v not in CATEGORIAS:
                erros.append("yc inválido")
            r[k] = (v, firme)
        elif k == "in":
            if v not in INTENCOES:
                erros.append("in inválido")
            r[k] = (v, firme)
        elif k in ("cr", "fr", "at"):
            if v not in ("0", "1"):
                erros.append(k + " é 0 ou 1")
            r[k] = (int(v) if v.isdigit() else 0, firme)
        elif k in ESCALAS:
            if not v.isdigit() or int(v) > ESCALAS[k][1]:
                erros.append("%s vai de 0 a %d" % (k, ESCALAS[k][1]))
            else:
                r[k] = (int(v), firme)
        else:
            erros.append("chave desconhecida " + k)
    falta = [k for k in OBRIG + (OBRIG_Q if tem_query else []) if k not in r]
    if falta:
        erros.append("faltou " + " ".join(falta))
    if n_afirm and not af and not any("af" in e for e in erros):
        erros.append("faltou af")
    baixos = [k for k in ("ef", "or", "ha", "ex", "ob", "tr") if k in r and r[k][0] <= 1]
    if (flags or baixos) and not nota.strip():
        erros.append("flag ou escala em 0 ou 1 exige a nota depois de |")
    r.pop("fl", None)
    return {"r": {k: list(v) for k, v in r.items()}, "fl": flags, "af": af, "nota": nota.strip()}, erros
