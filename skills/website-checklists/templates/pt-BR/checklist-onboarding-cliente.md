# Checklist de onboarding de cliente de SEO e GEO

O que precisa estar pronto nas primeiras semanas de um projeto: acessos, Google Search Console, GA4, Perfil da Empresa no Google, dados de entidade e a linha de base da medição. Sem linha de base, nenhum relatório futuro tem com o que comparar.

## Como usar

- Prioridade 1: primeira semana. Prioridade 2: primeiro mês. Prioridade 3: quando houver tempo.
- Responsável indica quem executa: cliente, agência ou os dois.
- Acesso é sempre por convite de usuário na conta do cliente. Senha não circula por e-mail nem chat.
- Item que não se aplica fica marcado como "não se aplica", com o motivo.

## Acessos

- [ ] **Acesso ao registro do domínio** (P1, cliente). No Brasil, Registro.br. Confirma quem é o titular e quando o domínio vence.
- [ ] **Acesso ao DNS** (P1, cliente). Cloudflare ou o provedor de DNS. Necessário para verificar propriedades e fazer redirecionamentos.
- [ ] **Acesso à hospedagem ou à plataforma** (P1, cliente). Inclui backup, logs do servidor e configuração de cache.
- [ ] **Usuário próprio no CMS** (P1, cliente). Com o papel mínimo que o trabalho exige. Nunca o usuário de outra pessoa.
- [ ] **Usuário no Google Search Console** (P1, cliente). Na propriedade de domínio, quando existir.
- [ ] **Usuário no GA4** (P1, cliente). Papel de editor para configurar eventos; analista basta para só ler.
- [ ] **Acesso ao Google Tag Manager** (P2, cliente). Quando as tags passam pelo GTM.
- [ ] **Gerente no Perfil da Empresa no Google** (P1, cliente). Para negócios com endereço ou área de atendimento.
- [ ] **Bing Webmaster Tools** (P2, agência). Pode importar o site do Search Console. O índice do Bing alimenta o Copilot.
- [ ] **Bing Places e Apple Business Connect** (P3, os dois). Para negócios locais. Veja [diretorios-seo-local](https://github.com/LucasFerrazSEO/diretorios-seo-local).
- [ ] **Mapa de calor e gravação de sessão** (P3, agência). Só depois do consentimento, onde a lei exige.
- [ ] **Onde os pedidos chegam** (P2, cliente). CRM, e-mail ou WhatsApp. Serve para cruzar conversão com origem e qualidade.
- [ ] **Senhas em gerenciador de senhas** (P1, os dois). Quando um acesso não aceita convite, a senha vai por gerenciador compartilhado, com autenticação em dois fatores.

## Google Search Console

- [ ] **Propriedade de domínio verificada por DNS** (P1, agência). Cobre http, https, www e subdomínios em uma propriedade só.
- [ ] **Sitemap enviado e lido sem erro** (P1, agência). Só URLs canônicas, com status 200 e lastmod real.
- [ ] **Relatório de indexação lido** (P1, agência). Páginas indexadas e não indexadas, com o motivo de cada grupo.
- [ ] **Ações manuais e problemas de segurança** (P1, agência). Conferir que não há pendência. Havendo, ela vem antes de qualquer outro trabalho.
- [ ] **Exportação de consultas e páginas** (P1, agência). O Search Console guarda 16 meses. Salve a exportação como parte da linha de base.

## GA4

- [ ] **Tag em todas as páginas, sem duplicidade** (P1, agência). Duas tags na mesma página dobram as sessões.
- [ ] **Consentimento configurado** (P1, os dois). Medição só depois do aceite, onde a lei exige. Conferir com o jurídico do cliente.
- [ ] **Conversões como eventos principais** (P1, agência). Formulário enviado com sucesso (não só clicado), clique no WhatsApp, clique para ligar.
- [ ] **Conversão de teste conferida no Tempo real** (P1, agência). Um envio de teste por tipo de conversão, depois excluído da análise.
- [ ] **Retenção de dados em 14 meses** (P1, agência). O padrão do GA4 é 2 meses, o que limita as explorações.
- [ ] **Grupo de canais para assistentes de IA** (P2, agência). Separa ChatGPT, Perplexity, Gemini, Claude e outros do canal genérico de referência. Veja [ai-referrer-report](https://github.com/LucasFerrazSEO/ai-referrer-report).
- [ ] **Tráfego interno e de desenvolvimento excluído** (P2, agência). Equipe, agência e ambientes de teste.
- [ ] **Registro de mudanças de medição** (P2, agência). Data de cada mudança em tag, consentimento ou evento. Comparação só com 28 dias de dado depois da última mudança.

## Perfil da Empresa no Google

- [ ] **Cliente como proprietário principal** (P1, cliente). O perfil é da empresa, não de quem presta o serviço.
- [ ] **Categoria principal e secundárias** (P1, agência). A categoria principal pesa mais que qualquer texto do perfil.
- [ ] **Nome, endereço e telefone consistentes** (P1, agência). Iguais no site, no perfil, no registro oficial e nos diretórios. Veja [diretorios-seo-local](https://github.com/LucasFerrazSEO/diretorios-seo-local).
- [ ] **Serviços, horários, área e fotos reais** (P2, os dois). Foto de banco de imagem não conta como prova.
- [ ] **Processo de avaliações** (P2, cliente). Pedir a todo cliente atendido e responder todas, sem oferecer nada em troca.
- [ ] **Perfis duplicados ou antigos** (P2, agência). Endereço antigo, nome antigo, perfil criado por terceiro.

## Dados de entidade

- [ ] **Nome oficial da marca** (P1, cliente). Uma grafia só, usada no site, no schema, nos perfis e nos diretórios.
- [ ] **Fatos verificáveis da empresa** (P1, cliente). Razão social, registro, data de fundação, endereço, telefone, e-mail, cada um com documento ou fonte pública.
- [ ] **Pessoas responsáveis** (P2, cliente). Fundadores e responsáveis técnicos, com bio, registro profissional quando houver e perfil público.
- [ ] **Logo e imagens oficiais** (P2, cliente). Em alta resolução, em URL estável do próprio site.
- [ ] **Perfis oficiais para sameAs** (P1, agência). Só perfis que existem, respondem e são da marca. Veja [entity-sameas-check](https://github.com/LucasFerrazSEO/entity-sameas-check).
- [ ] **Organization ou LocalBusiness em JSON-LD** (P2, agência). Com @id estável e os mesmos fatos da lista acima. Veja [schema-org-templates-br](https://github.com/LucasFerrazSEO/schema-org-templates-br).
- [ ] **Como as IAs descrevem a marca hoje** (P1, agência). Pergunte quem é a empresa em cada superfície e anote erros de nome, cidade, serviço e data.

## Linha de base

- [ ] **Posição das buscas prioritárias** (P1, agência). Com data, ferramenta e localização da consulta.
- [ ] **Rodada inicial de citação em IA** (P1, agência). Prompts fixos nas superfícies de IA, com data e texto bruto guardado. Veja [geo-measurement-protocol](https://github.com/LucasFerrazSEO/geo-measurement-protocol).
- [ ] **Tráfego orgânico e conversões** (P1, agência). Dos últimos 3 a 12 meses, conforme o dado disponível.
- [ ] **Auditoria técnica inicial** (P1, agência). Indexação, velocidade, celular, schema, robots.txt e redirecionamentos. Veja [website-seo-geo-checklists](https://github.com/LucasFerrazSEO/website-seo-geo-checklists).
- [ ] **Medida que não existe fica como n/d** (P1, agência). Nunca estimar um número para preencher a linha de base.

## Combinados

- [ ] **Fluxo de aprovação** (P1, os dois). Para texto e para mudança técnica, com prazo.
- [ ] **Canal e frequência de contato** (P2, os dois). Um canal oficial, para que decisão não se perca em conversa paralela.
- [ ] **Data do relatório mensal e quem recebe** (P2, os dois). Use o modelo de relatório mensal deste repositório.
- [ ] **Saída do projeto** (P2, os dois). Como os acessos são removidos e os dados devolvidos no fim do contrato.

---

Modelo do repositório [seo-geo-templates](https://github.com/LucasFerrazSEO/seo-geo-templates), de [Lucas Ferraz](https://lucasferraz.com), sob licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pode adaptar e usar com seus clientes, mantendo o crédito.
