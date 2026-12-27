# Skills de SEO e GEO para Claude Code

[English](README.md) | **Português** | [Español](README.es.md)

Dezesseis skills de SEO e de Generative Engine Optimization (GEO) para o Claude Code e para outros agentes que leem `SKILL.md`. O agente trabalha com evidência. Onze skills rodam scripts que medem, e o achado sai de código que você pode ler, rodar e colocar no CI. Cinco respondem a partir de dados conferidos, guias e checklists, com a fonte de cada regra.

Por [Lucas Ferraz](https://lucasferraz.com), especialista em SEO e GEO no Brasil desde 2007. Código sob MIT, dados sob CC BY 4.0. Para citar, veja [Como citar](#como-citar).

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

## O que este plugin não faz

- Não promete posição no Google nem citação por sistemas de IA. As checagens removem obstáculos conhecidos e descrevem o que foi medido.
- Não escreve o seu conteúdo. As skills revisam, medem e planejam.
- Não chama API paga. Um parâmetro opcional (`serp_overlap.py --fetch`) usa uma chave de API de busca, se você tiver.
- A `brazil-compliance` é uma checagem de conteúdo com a fonte oficial de cada regra. Não é orientação jurídica.

## Idioma

Os arquivos `SKILL.md` estão em inglês. As mensagens dos scripts, o `--help`, os arquivos exportados e o relatório da quality rater saem em inglês, e o agente responde no seu idioma. Os nomes de opção em português dos repositórios de origem também funcionam. As heurísticas da `pt-br-prose-lint` e as listas de muletas da `geo-lint` são próprias do português. Os dados da `ai-visibility-measure`, da `brazil-compliance`, da `local-seo`, da `international-seo` e da `backlink-types` estão em inglês, português e espanhol. Os checklists da `website-checklists` estão em português do Brasil, e os modelos, nos três idiomas.

## De onde vêm os scripts e os dados

Os scripts e os dados vêm de 39 repositórios abertos do mesmo autor, cada um com documentação completa: [github.com/LucasFerrazSEO](https://github.com/LucasFerrazSEO). Neste plugin, a saída dos scripts está em inglês; as checagens e os limiares são os mesmos dos repositórios de origem. A exceção é a `quality-rater`, publicada primeiro aqui. Este plugin muda por versão. Veja o [CHANGELOG.md](CHANGELOG.md).

## Testes

```
python tests/validate.py
```

Confere todo `SKILL.md` (frontmatter, nome, tamanho da descrição), todo caminho de script citado por uma skill e roda os exemplos sem rede.

## Como contribuir

Abra uma issue com a entrada que gerou um achado errado ou ausente. Falso positivo com arquivo reproduzível é o relato mais útil.

## Como citar

Ferraz, L. (2026). *SEO and GEO skills for Claude Code* (versão 1.0.0). https://github.com/LucasFerrazSEO/seo-geo-skills

Metadados de citação em [CITATION.cff](CITATION.cff).

## Licença

Código e modelos de JSON-LD: [MIT](LICENSE). Dados e textos (`*.json` em `data/`, `ai_bots.json`, o protocolo de medição, a especificação do topical map, o guia internacional, os checklists e os modelos de documento): [CC BY 4.0](LICENSE-DATA).
