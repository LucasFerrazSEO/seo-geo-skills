[English](README.md) · **Português (Brasil)** · [Español](README.es.md)

# Skills de SEO e GEO para Claude Code

[![Code: MIT](https://img.shields.io/badge/Code-MIT-yellow.svg)](LICENSE) [![Data: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg) [![validate](https://github.com/LucasFerrazSEO/seo-geo-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/LucasFerrazSEO/seo-geo-skills/actions/workflows/validate.yml)

**Skills de SEO e GEO** são instruções e ferramentas que ensinam um agente de IA a fazer bem uma tarefa de otimização para busca. Este plugin do Claude Code tem dezesseis delas, para SEO e Generative Engine Optimization (GEO), e elas também funcionam em outros agentes que leem `SKILL.md`.

Um agente de IA que audita um site pode dar uma opinião com cara de medição. Aqui o achado vem de evidência. Onze skills rodam scripts que você pode ler, rodar e colocar no CI, e cinco respondem a partir de dados conferidos, guias e checklists, com a fonte de cada regra.

Criado e mantido por Lucas Ferraz, especialista em SEO e Generative Engine Optimization no Brasil, com código sob licença MIT e dados sob CC BY 4.0. Para citar, use **Cite this repository** no GitHub (`CITATION.cff`).

```mermaid
flowchart LR
  A["<b>Planejar</b><br/><br/>topical-map<br/>local-seo<br/>international-seo<br/>backlink-types"]:::item
  B["<b>Escrever e revisar</b><br/><br/>geo-lint<br/>quality-rater<br/>snippet-check<br/>pt-br-prose-lint<br/>brazil-compliance"]:::item
  C["<b>Corrigir o site</b><br/><br/>ai-readiness<br/>schema-graph<br/>site-structure<br/>cannibalization<br/>website-checklists"]:::item
  D["<b>Medir</b><br/><br/>ai-visibility-measure<br/>ai-traffic"]:::item
  A --> B --> C --> D
  classDef item fill:#dbe7f5,stroke:#1f3a5f,color:#10233b
```

As skills são independentes. Use uma só ou siga a ordem de um projeto.

## Sumário

- [Resumo rápido](#resumo-rápido)
- [Instalação](#instalação)
- [Skills](#skills)
- [Primeiras perguntas para testar](#primeiras-perguntas-para-testar)
- [Como funciona](#como-funciona)
- [Idioma](#idioma)
- [De onde vêm os scripts e os dados](#de-onde-vêm-os-scripts-e-os-dados)
- [Perguntas](#perguntas)
- [Limitações](#limitações)
- [Repositórios relacionados](#repositórios-relacionados)
- [Testes](#testes)
- [Como contribuir](#como-contribuir)
- [Como citar](#como-citar)
- [Autor](#autor)
- [Licença](#licença)

## Resumo rápido

| | |
|---|---|
| O que é | Plugin do Claude Code com 16 skills de SEO e GEO, os scripts e os dados delas |
| Para quem é | Profissionais de SEO e GEO, desenvolvedores, equipes de conteúdo e agências que trabalham com um agente de IA |
| Problema que resolve | Auditorias escritas por IA com achado inventado, número sem fonte e resultado que ninguém consegue repetir |
| O que inclui | Checagens de linha de comando, 374 prompts para medir visibilidade em IA, 326 diretórios de empresas, 47 modelos de JSON-LD, 20 checklists e as regras brasileiras de publicidade das profissões regulamentadas |
| Requisitos | Claude Code ou outro agente que leia `SKILL.md`. Python 3.9 ou mais novo para os scripts |
| Custo | Gratuito e sem cadastro. Nenhuma API paga é obrigatória |
| Idiomas | Skills e saída dos scripts em inglês. Dados em até três idiomas, veja [Idioma](#idioma) |
| Limitações | Não executa JavaScript, não escreve conteúdo e não prevê posição |
| Licença | Código MIT, dados CC BY 4.0 |
| Autor | Lucas Ferraz |

## Instalação

No Claude Code:

```
/plugin marketplace add LucasFerrazSEO/seo-geo-skills
/plugin install seo-geo-skills@seo-geo-skills
```

Em outro agente, copie a pasta da skill desejada de `skills/` para o diretório de skills do agente. Cada pasta funciona sozinha.

Python 3.9 ou mais novo. A maior parte dos scripts usa só a biblioteca padrão. Os que buscam páginas pedem:

```
pip install -r requirements.txt
```

## Skills

| Skill | Pergunte | O que roda |
|---|---|---|
| [`geo-lint`](skills/geo-lint/SKILL.md) | "A busca por IA consegue citar esta página?" | 5 checagens sem rede: tamanho de parágrafo e abertura vaga, abertura de seção que se sustenta sozinha, estrutura de headings, FAQ visível contra `FAQPage`, diretivas `nosnippet` |
| [`ai-readiness`](skills/ai-readiness/SKILL.md) | "O GPTBot e o ClaudeBot conseguem ler meu site?" | nota técnica de 0 a 100, robots.txt contra uma lista de robôs de IA com fonte, validador de llms.txt, página em texto |
| [`schema-graph`](skills/schema-graph/SKILL.md) | "Meu JSON-LD está conectado?" | integridade do `@graph` (`@id`, referências, nós soltos), auditoria de `sameAs` com Wikidata, 12 modelos de JSON-LD para empresas brasileiras e 35 internacionais |
| [`cannibalization`](skills/cannibalization/SKILL.md) | "Estas duas páginas competem entre si?" | export do Search Console dividido por URL, sobreposição do top 10 entre buscas, tipo de página dominante em uma página de resultados |
| [`site-structure`](skills/site-structure/SKILL.md) | "Quais páginas estão órfãs ou duplicadas?" | rastreamento de links internos, auditoria de `lastmod` do sitemap, páginas e seções quase duplicadas sem o texto do template |
| [`ai-visibility-measure`](skills/ai-visibility-measure/SKILL.md) | "O ChatGPT e o Gemini recomendam minha marca?" | protocolo aberto de medição, 374 prompts para 25 nichos em três idiomas, registro e resumo de rodadas |
| [`ai-traffic`](skills/ai-traffic/SKILL.md) | "Os robôs de IA visitam meu site, e quantas visitas vêm do ChatGPT?" | acessos de robôs de IA no log do servidor, sessões e conversões vindas de assistentes de IA em um export do GA4, regex para grupo de canais do GA4 |
| [`snippet-check`](skills/snippet-check/SKILL.md) | "O Google vai cortar meu título?" | largura estimada em pixels do título e da descrição no desktop e no celular, existência e tamanho real da `og:image` |
| [`local-seo`](skills/local-seo/SKILL.md) | "Onde cadastro minha empresa?" | 326 diretórios em 14 países, 26 campos do Perfil da Empresa no Google com limites e regras, políticas de avaliação de 11 plataformas |
| [`international-seo`](skills/international-seo/SKILL.md) | "Meu hreflang está certo?" | guia com fontes oficiais, 16 casos com o tipo de evidência, estrutura de URL de 14 sites grandes, exemplos corretos |
| [`backlink-types`](skills/backlink-types/SKILL.md) | "Este link é seguro?" | 29 tipos de link e de menção com quem fala, `rel` exigido, efeito em SEO e GEO e risco |
| [`website-checklists`](skills/website-checklists/SKILL.md) | "O que confiro antes de lançar o site?" | 20 checklists, do domínio à loja virtual, e modelos de briefing, onboarding e relatório mensal em três idiomas |
| [`topical-map`](skills/topical-map/SKILL.md) | "Quais páginas este site deve ter?" | formato aberto de mapa com JSON Schema e CLI validadora (`validate`, `render`, `coverage`, `diff`) |
| [`quality-rater`](skills/quality-rater/SKILL.md) | "Avalie esta página como um quality rater" | fatos da página extraídos por código, rubrica fechada, regras de nota das Search Quality Rater Guidelines do Google, relatório em HTML de uma página ou do site inteiro |
| [`pt-br-prose-lint`](skills/pt-br-prose-lint/SKILL.md) | "Este texto está com cara de genérico?" | seis padrões estruturais em português do Brasil, densidade de keyword e n-gramas mais frequentes |
| [`brazil-compliance`](skills/brazil-compliance/SKILL.md) | "Médico pode publicar foto de antes e depois?" | regras de publicidade de 11 conselhos profissionais e 14 setores regulados, 39 obrigações legais de um site de empresa, cada uma com a norma oficial |

## Primeiras perguntas para testar

Depois de instalar, peça em linguagem comum e diga qual página, arquivo ou site conferir:

- **Antes de publicar:** "Veja se a busca por IA consegue citar o rascunho.html";
- **Robôs de IA:** "O GPTBot e o ClaudeBot conseguem ler example.com?";
- **Search Console:** "Ache as buscas divididas entre duas URLs neste export";
- **Qualidade:** "Avalie example.com/servicos como um quality rater".

## Como funciona

Cada skill é uma pasta com um `SKILL.md` e os scripts que ela chama ou os dados que ela lê.

1. Você pede em linguagem comum. O agente escolhe a skill pela descrição.
2. O agente roda o script no seu arquivo, URL ou export, ou consulta a regra nos dados.
3. O agente relata o que foi encontrado, com a evidência ou a fonte, e propõe a mudança.

O agente recebe a instrução de não acrescentar achado próprio em nome de um script, de não inventar número e de não prometer resultado. Todo limiar é um padrão que você muda por parâmetro, e nenhum é apresentado como número usado por um buscador.

Você também pode rodar qualquer script direto:

```
python skills/geo-lint/scripts/citability_lint.py pagina.html --strict
python skills/cannibalization/scripts/gsc_cannibalization_finder.py skills/cannibalization/examples/gsc-export-example.csv
cd skills/topical-map && python -m topicalmap validate templates/topical-map.json
```

## Idioma

Os arquivos `SKILL.md` estão em inglês. As mensagens dos scripts, o `--help`, os arquivos exportados e o relatório da quality rater saem em inglês, e o agente responde no seu idioma. Os nomes de opção em português dos repositórios de origem também funcionam. As heurísticas da `pt-br-prose-lint` e as listas de muletas da `geo-lint` são próprias do português. Os dados da `ai-visibility-measure`, da `brazil-compliance`, da `local-seo`, da `international-seo` e da `backlink-types` estão em inglês, português e espanhol. Os checklists da `website-checklists` estão em português do Brasil, e os modelos, nos três idiomas.

## De onde vêm os scripts e os dados

Os scripts e os dados vêm de 39 repositórios abertos do mesmo autor, cada um com documentação completa: [github.com/LucasFerrazSEO](https://github.com/LucasFerrazSEO). Neste plugin, a saída dos scripts está em inglês; as checagens e os limiares são os mesmos dos repositórios de origem. A exceção é a `quality-rater`, publicada primeiro aqui. Este plugin muda por versão. Veja o [CHANGELOG.md](CHANGELOG.md).

## Perguntas

### O que é uma skill do Claude Code?

Uma skill do Claude Code é uma pasta com um arquivo `SKILL.md` que diz ao agente quando agir e quais passos seguir. Ela pode trazer scripts e dados. O agente lê a descrição de cada skill e carrega a que corresponde ao seu pedido.

### Como saber se o ChatGPT e o Claude conseguem ler meu site?

A skill `ai-readiness` compara o robots.txt com uma lista de robôs de IA com fonte, valida o llms.txt e mostra a página em texto. Ela dá uma nota técnica de 0 a 100. Para saber se os robôs visitaram mesmo o site, use a `ai-traffic` com o log do servidor.

### Como encontrar canibalização de palavras-chave com o Claude Code?

A skill `cannibalization` lê um export do Google Search Console com consulta e página e lista as buscas divididas entre URLs. Quando a dúvida é fazer uma página ou duas, ela compara os dez primeiros resultados das duas buscas.

### O plugin envia meus dados para algum lugar?

O plugin não tem servidor nem telemetria. Os scripts que trabalham com URL fazem requisições ao site que você informa, e a auditoria de `sameAs` também lê os perfis linkados e o Wikidata. O que o agente lê é processado pelo provedor do seu agente, nos termos dele.

### As skills servem para sites que não estão em português?

Sim. As skills técnicas, de medição e de planejamento não dependem do idioma do site. Duas partes são próprias do português do Brasil, a `pt-br-prose-lint` e as listas de muletas da `geo-lint`, e a `brazil-compliance` cobre só regras brasileiras.

### Estas skills garantem citação no ChatGPT ou no AI Overviews do Google?

Não. Nenhuma ferramenta garante citação ou posição. As checagens removem obstáculos conhecidos, como um robô bloqueado ou uma diretiva `nosnippet`, e a `ai-visibility-measure` registra o que os assistentes responderam ao longo do tempo.

## Limitações

- Não promete posição no Google nem citação por sistemas de IA. As checagens removem obstáculos conhecidos e descrevem o que foi medido.
- Não escreve o seu conteúdo. As skills revisam, medem e planejam.
- Não chama API paga. Um parâmetro opcional (`serp_overlap.py --fetch`) usa uma chave de API de busca, se você tiver.
- A `brazil-compliance` é uma checagem de conteúdo com a fonte oficial de cada regra. Não é orientação jurídica.
- Os scripts leem o HTML que o servidor envia e não executam JavaScript.
- As larguras em pixels são estimativas, e o Google pode reescrever qualquer título ou descrição.

## Repositórios relacionados

- [seo-geo-toolkit](https://github.com/LucasFerrazSEO/seo-geo-toolkit): 19 destas checagens em um pacote Python, com linha de comando e servidor MCP;
- [topical-map-seo-geo](https://github.com/LucasFerrazSEO/topical-map-seo-geo): método, formato de arquivo e exemplos da skill `topical-map`;
- [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol): como medir citações por sistemas de IA;
- [ai-recommendation-benchmark-brazil](https://github.com/LucasFerrazSEO/ai-recommendation-benchmark-brazil): dados abertos sobre quem as IAs recomendam no Brasil, por segmento e data;
- [ai-readiness-check](https://github.com/LucasFerrazSEO/ai-readiness-check): a nota técnica como ferramenta avulsa;
- [ai-bots-list](https://github.com/LucasFerrazSEO/ai-bots-list): lista versionada de robôs de IA com fontes;
- [gsc-cannibalization-finder](https://github.com/LucasFerrazSEO/gsc-cannibalization-finder): a checagem do Search Console como ferramenta avulsa;
- [website-seo-geo-checklists](https://github.com/LucasFerrazSEO/website-seo-geo-checklists): os checklists da skill `website-checklists`.

## Testes

```
python tests/validate.py
```

Confere todo `SKILL.md` (frontmatter, nome, tamanho da descrição), todo caminho de script citado por uma skill e roda os exemplos sem rede.

## Como contribuir

Abra uma issue com a entrada que gerou um achado errado ou ausente. Falso positivo com arquivo reproduzível é o relato mais útil.

## Como citar

Ferraz, L. (2026). *SEO and GEO skills for Claude Code* (versão 1.0.1). https://github.com/LucasFerrazSEO/seo-geo-skills

Metadados de citação em [CITATION.cff](CITATION.cff).

## Autor

[Lucas Ferraz](https://lucasferraz.com) é especialista em SEO, criação de sites e Generative Engine Optimization e fundador da [Lucas Ferraz SEO](https://lucasferrazseo.com). ORCID: [0009-0004-1265-7226](https://orcid.org/0009-0004-1265-7226).

## Licença

Código e modelos de JSON-LD: [MIT](LICENSE). Dados e textos (`*.json` em `data/`, `ai_bots.json`, o protocolo de medição, a especificação do topical map, o guia internacional, os checklists e os modelos de documento): [CC BY 4.0](LICENSE-DATA).
