# INKVERSE — Etapa 30: pesquisa unificada

## Objetivo
Adicionar ordenação determinística aos resultados do catálogo unificado sem criar outra fonte de dados nem alegar integração remota inexistente.

## Implementação
`HomeDiscoveryPolicy.search` aplica os filtros existentes (formato e gêneros) e ordena os resultados por relevância textual: título exato, prefixo do título, ocorrência no título e ocorrência no subtítulo. Empates preservam a ordem original. Consulta vazia mantém a ordem filtrada.

## Limites
A função opera sobre `HomeCatalogItem` fornecidos pelos adaptadores. Não consulta provedores de rede, não implementa paginação e não inclui anime sem adaptador que forneça esses itens. A integração remota continua dependendo dos repositórios/fontes existentes e do tratamento de falhas por provedor.

## Testes adicionados
- Ordenação por relevância textual.
- Preservação da ordem para consulta vazia com filtro de formato.
