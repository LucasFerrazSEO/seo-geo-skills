# Regras de nota aplicadas pelo qr_regras.py

Fonte: Search Quality Rater Guidelines, 11/09/2025. A coluna "Seção" aponta a seção das diretrizes que sustenta cada regra. Este arquivo só diz o que o código faz.

Escala de Page Quality: Lowest, Lowest+, Low, Low+, Medium, Medium+, High, High+, Highest. É ordinal: não há pontos nem pesos.

## Ordem de decisão

| Ordem | Condição | Resultado | Seção |
|---|---|---|---|
| 0 | página ilegível, MC atrás de assinatura, pornografia, idioma fora do locale (inglês não conta) | sem nota | 10.1, 15.x |
| 1 | propósito nocivo; página só para o dono; qualquer flag dan, odi, des, eng, gol, lix, cop, obs firme; confiança 0; esforço 0 e originalidade 0; nenhuma informação do responsável em página YMYL ou loja; MC bloqueado; título muito enganoso; YMYL claro sem expertise nem experiência; inexatidões múltiplas em página informativa; reputação muito negativa | Lowest (basta um) | 4.0 a 4.6 |
| 2 | E-E-A-T inadequado (confiança 1, ou experiência e expertise até 1) | Low, sem compensação | 5.1 |
| 3 | MC baixo; cumpre mal o propósito; inexatidão leve em página informativa; título exagerado; anúncio que distrai; informação insatisfatória em página YMYL, loja ou notícia; conteúdo sensível sem criador; flags con, exa, fil, aba firmes; reputação negativa | Low (basta um) | 5.0 a 5.6 |
| 4 | um único atributo de Low (fora E-E-A-T) ao lado de critério de High | Medium, marcado "mista: revisar" | 6.1 |
| 5 | pré-condições (propósito benéfico, título resume, anúncio não atrapalha, informação adequada; em YMYL claro, confiança e exatidão altas) e ao menos um critério: MC alto, E-E-A-T alto, reputação positiva | High (um critério), High+ (dois ou três) | 7.0 |
| 6 | o mesmo, com um critério em nível muito alto, dois ou mais critérios e nenhuma suspeita | Highest | 8.0 |
| 7 | resto | Medium; Medium+ se há um critério de High sem as pré-condições | 6.0 |

## Modelo próprio (não é texto das QRG)

- Flag ou alerta não firme vira "suspeita": uma segura a nota em High; duas ou mais, em Medium+.- High+ para dois ou três critérios de High.
- Página de referência sem nenhuma fonte externa não passa de Medium+ (leitura de 9.1).
- A pré-nota de risco da triagem (soma de alertas do código) serve só para escolher o que julgar. Não é nota.

## Needs Met (só com query)

O modelo dá o nível; o código aplica os tetos: flag Foreign Language dá Fails to Meet (15.4.2); PQ Lowest fora de query de navegação dá Fails to Meet (14.0); Fully Meets só com intenção Website ou Know Simple (13.2); página não confiável, inexata ou abandonada fica abaixo de Highly Meets (14.0); título muito enganoso tem teto Slightly Meets (13.5); query que pede conteúdo recente com página velha tem teto Slightly Meets (18.0).
