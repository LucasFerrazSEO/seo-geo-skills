# Briefing de conteúdo por página

Um briefing por página, nova ou atualizada. Ele junta o que a página precisa para ser achada na busca, citada pelas IAs e gerar contato, antes de alguém escrever a primeira linha.

## Como usar

- Preencha com dado conferido: volume com fonte e data, SERP lida no dia, fatos com fonte primária.
- Em página que já recebe tráfego ou é citada, o trecho que ranqueia fica como está. O briefing diz o que entra, não reescreve o que funciona.
- Campo sem dado fica em branco ou como n/d.
- Guarde o briefing junto com a página publicada, para a próxima atualização.

## Página

| Campo | O que escrever | Resposta |
|---|---|---|
| **URL ou slug proposto** | Curto, com a keyword principal, sem data. | |
| **Tipo de página** | Serviço, artigo, glossário, categoria, página local, ferramenta. | |
| **Nova ou atualização** | Se for atualização: o que já ranqueia ou é citado, e fica. | |
| **Responsáveis e prazo** | Quem escreve, quem revisa, quem aprova, data. | |

## Busca

| Campo | O que escrever | Resposta |
|---|---|---|
| **Keyword principal** | Com volume mensal, fonte e data da consulta. | |
| **Keywords relacionadas** | Só as que a mesma página consegue atender. Veja [serp-overlap](https://github.com/LucasFerrazSEO/serp-overlap). | |
| **Intenção de busca** | Informacional, comercial, transacional ou local, com a frase do que a pessoa quer resolver. | |
| **Tipo dominante no top 10** | Lista, guia, página de serviço, ferramenta, vídeo. Lido na SERP do dia. Veja [serp-dominant-type](https://github.com/LucasFerrazSEO/serp-dominant-type). | |
| **Recursos da SERP** | AI Overview, perguntas relacionadas, pacote local, vídeos, imagens. | |
| **Outras páginas do site no mesmo termo** | Se existir, decidir qual é a dona do termo antes de escrever. Veja [gsc-cannibalization-finder](https://github.com/LucasFerrazSEO/gsc-cannibalization-finder). | |

## IA e citação

| Campo | O que escrever | Resposta |
|---|---|---|
| **Perguntas que a página deve responder em uma IA** | Do jeito que o cliente pergunta, em linguagem natural. | |
| **Subperguntas prováveis** | O que a IA costuma buscar para montar a resposta: preço, prazo, comparação, requisitos, riscos. | |
| **Quem é citado hoje** | Fontes e marcas que as IAs citam para essas perguntas, com data e superfície. | |
| **O que nenhuma fonte citada responde** | Dado próprio, experiência, exemplo ou critério que só esta página vai ter. | |

## Leitor

| Campo | O que escrever | Resposta |
|---|---|---|
| **Quem lê e em que momento** | Perfil e etapa da decisão: entendendo o problema, comparando, pronto para contratar. | |
| **Resposta direta** | A resposta em duas frases, que abre a página e se sustenta sozinha. Veja [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint). | |
| **Objeções a tratar** | Tiradas do briefing de SEO ou do comercial. | |

## Estrutura

| Campo | O que escrever | Resposta |
|---|---|---|
| **H1** | Com a keyword principal. Em atualização, mantém o trecho que já ranqueia. | |
| **Título SEO** | Medido em pixels, não em caracteres, para não ser cortado. Veja [snippet-pixel-measure](https://github.com/LucasFerrazSEO/snippet-pixel-measure). | |
| **Meta description** | O que a pessoa encontra na página e o próximo passo. | |
| **H2 e H3 propostos** | Cada H2 responde uma subpergunta. Sem pular nível de título. Veja [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint). | |
| **Formatos** | Tabela, lista, passo a passo, FAQ, calculadora. O que a SERP e as IAs mostram para o termo. | |
| **Entidades e termos que precisam aparecer** | Nomes, conceitos, normas, lugares e marcas ligados ao tema. | |
| **Fatos e fontes** | Cada número com fonte primária e ano. Sem fonte, linguagem cautelosa ou o número sai. | |
| **Imagens e vídeo** | Originais quando possível, com texto alternativo descritivo. | |

## Links

| Campo | O que escrever | Resposta |
|---|---|---|
| **Links que entram** | Páginas do site que vão linkar para esta, com a âncora de cada uma. Veja [internal-link-audit](https://github.com/LucasFerrazSEO/internal-link-audit). | |
| **Links internos que saem** | Um link por URL de destino, com âncora descritiva. | |
| **Fontes externas** | Documentação oficial, norma, estudo, com data de acesso. | |

## Conversão

| Campo | O que escrever | Resposta |
|---|---|---|
| **Ação principal** | O que a pessoa deve fazer depois de ler e o texto do botão. | |
| **Prova perto da ação** | Avaliação, case autorizado, registro profissional, garantia por escrito. | |
| **Formulário e evento de conversão** | Qual formulário e qual evento principal do GA4 registra o envio. | |
| **Conferência no celular** | Botão visível, formulário que funciona, nada cobrindo o conteúdo. | |

## Publicação

| Campo | O que escrever | Resposta |
|---|---|---|
| **Schema** | Tipos em JSON-LD. FAQ visível igual ao FAQPage, pergunta por pergunta. Veja [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check). | |
| **Afirmações proibidas** | Promessa de posição ou de resultado, número sem fonte, termos vetados pelo setor. | |
| **Revisão antes de publicar** | Fatos, links, título, meta, schema, celular, ortografia. | |
| **Quando medir de novo** | Posição e citação de 2 a 4 semanas depois de publicar, com a mesma ferramenta e os mesmos prompts. | |

---

Modelo do repositório [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates), de [Lucas Ferraz](https://lucasferraz.com), sob licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pode adaptar e usar com seus clientes, mantendo o crédito.
