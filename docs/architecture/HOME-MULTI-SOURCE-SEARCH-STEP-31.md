# INKVERSE — Etapa 31: coordenação de pesquisa em múltiplas fontes

## Objetivo

Criar uma fronteira de domínio para consultar fontes de catálogo independentes sem permitir que a falha de uma fonte interrompa as demais.

## Implementação

- `HomeCatalogSearchProvider`: contrato suspenso por fonte, com `sourceKey` estável.
- `HomeCatalogProviderResult`: resultado individual, incluindo erro isolado.
- `HomeCatalogSearchResult`: agrega itens e contadores de fontes bem-sucedidas/falhas.
- `HomeCatalogSearchCoordinator`: executa consultas em paralelo com `supervisorScope`, normaliza a consulta, adapta os registros e mescla IDs qualificados pela fonte.
- Cancelamentos de coroutine são propagados corretamente; exceções comuns de provedor são convertidas em resultado de falha.

## Limites

A etapa entrega o contrato e o coordenador. Não liga automaticamente as extensões Android existentes nem substitui `GlobalSearchViewModel`. Adaptadores concretos para fontes de mangá e anime, além da integração visual, permanecem pendentes. O resultado de cada fonte preserva a ordem dos provedores fornecidos.

## Verificação

Foram adicionados testes para falha isolada de provedor e normalização do termo de pesquisa. A execução dos testes e a compilação Android dependem do ambiente Gradle.
