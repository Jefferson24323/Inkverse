# INKVERSE — Etapa 27: contrato de descoberta

## Objetivo

Estabelecer um contrato neutro para pesquisa e filtragem do catálogo unificado, preparando a descoberta de mangás, manhwas, manhuas, HQs e animes.

## Implementado

- `HomeCatalogFormat` representa os cinco formatos de conteúdo e a opção `ALL`.
- `HomeCatalogItem` representa metadados mínimos recebidos de um adaptador de catálogo.
- `HomeDiscoveryFilter` reúne texto de pesquisa, formato e identificadores de gênero.
- `HomeDiscoveryPolicy` normaliza a pesquisa, limita o texto a 120 caracteres, normaliza IDs de gênero e filtra por formato, gênero e texto.
- Testes cobrem formato, pesquisa sem distinção de maiúsculas/minúsculas, combinação de gêneros, lista vazia de filtros e limite de texto.

## Limites deliberados

Esta etapa cria a política de domínio e o contrato de dados; não afirma que o catálogo remoto já esteja conectado. As fontes atuais não compartilham uma taxonomia universal de gêneros nem um modelo único de conteúdo. Um adaptador deve fornecer `HomeCatalogItem` usando metadados reais e identificadores de gênero estáveis. O formato não deve ser inferido apenas pelo título quando não houver metadados confiáveis.

A pesquisa global existente do Mihon continua sendo o fluxo operacional atual. A substituição ou unificação visual será feita depois que os adaptadores de catálogo estiverem definidos.
