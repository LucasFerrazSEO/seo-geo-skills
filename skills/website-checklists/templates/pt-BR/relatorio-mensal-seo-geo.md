# Relatório mensal de SEO e GEO

Modelo de relatório mensal com três blocos de números: busca (Google Search Console e Bing), IA (citação nas superfícies de IA e tráfego vindo de assistentes) e conversão. Cada métrica traz a fonte. O que não foi medido aparece como n/d.

## Como usar

- Compare períodos com o mesmo número de dias e o mesmo dia da semana de início.
- Número de conversão só entra em decisão com a medição conferida e 28 dias de dado depois da última mudança de tag, consentimento ou evento.
- Citação em IA vem de rodadas com prompts fixos, com data e texto bruto guardado. Uma rodada isolada é um retrato, não tendência.
- Tráfego de IA no GA4 é um piso: parte das visitas de assistentes chega sem referência e cai em tráfego direto.
- Métrica sem dado fica n/d. Nunca estime para completar a tabela.

## Cabeçalho

| Campo | O que escrever | Resposta |
|---|---|---|
| **Período e comparação** | Datas de início e fim dos dois períodos. | |
| **Status da medição** | Rascunho, parcial, pronto para validação ou liberado. Só "liberado" sustenta decisão por conversão. | |
| **Mudanças de medição no período** | Tag, consentimento, evento, tema ou formulário, com data. | |
| **Resumo em três frases** | O que mudou, a causa provável com o dado que a apoia, o próximo passo. | |

## Busca

| Métrica | Fonte | Este mês | Mês anterior | Variação | Observação |
|---|---|---|---|---|---|
| Cliques orgânicos | Search Console, Desempenho | | | | |
| Impressões | Search Console, Desempenho | | | | |
| CTR médio | Search Console, Desempenho | | | | |
| Posição média | Search Console, Desempenho (ler junto com as impressões) | | | | |
| Consultas que mais subiram e caíram | Search Console, comparação de períodos | | | | |
| Páginas que mais subiram e caíram | Search Console, comparação de períodos | | | | |
| Páginas indexadas e não indexadas | Search Console, Indexação de páginas, com o motivo | | | | |
| Posição das buscas prioritárias | Ferramenta de posição, com data e localização | | | | |
| Cliques no Bing | Bing Webmaster Tools, Desempenho da pesquisa | | | | |

## Citação nas superfícies de IA

Para cada superfície: prompts em que a marca foi citada ou recomendada sobre prompts medidos, na mesma rodada.

Veja [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol). Veja [citation-round-logger](https://github.com/LucasFerrazSEO/citation-round-logger).

| Métrica | Fonte | Este mês | Mês anterior | Variação | Observação |
|---|---|---|---|---|---|
| Google AI Overviews | Rodada de citação, prompts fixos | | | | |
| Google AI Mode | Rodada de citação, prompts fixos | | | | |
| Gemini | Rodada de citação, prompts fixos | | | | |
| ChatGPT | Rodada de citação, prompts fixos | | | | |
| Perplexity | Rodada de citação, prompts fixos | | | | |
| Claude | Rodada de citação, prompts fixos | | | | |
| Share of voice | Citações da marca sobre citações de todas as marcas na rodada | | | | |
| Páginas do site citadas como fonte | Links nas respostas da rodada; relatório de IA generativa do Search Console, quando disponível | | | | |
| Erros factuais sobre a marca | Respostas da rodada, com o trecho e a superfície | | | | |

## Tráfego vindo de IA

Veja [ai-referrer-report](https://github.com/LucasFerrazSEO/ai-referrer-report).

| Métrica | Fonte | Este mês | Mês anterior | Variação | Observação |
|---|---|---|---|---|---|
| Sessões vindas de assistentes de IA | GA4, origem ou referência classificada (piso) | | | | |
| Sessões por plataforma de IA | GA4, grupo de canais de IA | | | | |
| Páginas de entrada do tráfego de IA | GA4, página de destino filtrada pelo canal de IA | | | | |
| Conversões vindas de IA | GA4, eventos principais filtrados pelo canal de IA | | | | |
| Origens ambíguas | Origens que podem ser de IA, sem confirmação | | | | |

## Conversão

| Métrica | Fonte | Este mês | Mês anterior | Variação | Observação |
|---|---|---|---|---|---|
| Conversões por tipo | GA4, eventos principais (formulário, WhatsApp, ligação) | | | | |
| Conversões do orgânico | GA4, eventos principais no canal de busca orgânica | | | | |
| Taxa de conversão do orgânico | GA4, conversões sobre sessões do canal | | | | |
| Páginas que mais geraram conversão | GA4, página de destino com eventos principais | | | | |
| Conversão no celular e no computador | GA4, categoria de dispositivo | | | | |
| Pedidos qualificados | CRM ou registro do cliente | | | | |
| Interações no Perfil da Empresa | Perfil da Empresa, Desempenho (ligações, rotas, cliques no site) | | | | |
| Sinais de uso nas páginas de conversão | Mapa de calor: rolagem, cliques mortos, cliques de raiva | | | | |

## Trabalho e próximos passos

| Campo | O que escrever | Resposta |
|---|---|---|
| **O que foi feito** | Cada entrega com link e data. | |
| **Páginas publicadas e atualizadas** | URL, data e o que mudou. | |
| **Pendências do cliente** | Acessos, aprovações, informações que travam o trabalho. | |
| **Plano do próximo mês** | Em ordem de prioridade, cada item ligado a um número deste relatório. | |
| **Notas sobre o dado** | O que ficou n/d e por quê, amostra pequena, mudança de medição. | |

---

Modelo do repositório [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates), de [Lucas Ferraz](https://lucasferraz.com), sob licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pode adaptar e usar com seus clientes, mantendo o crédito.
