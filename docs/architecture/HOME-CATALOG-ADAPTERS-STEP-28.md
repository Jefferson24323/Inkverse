# INKVERSE — Etapa 28: adaptadores de catálogo

## Objetivo
Definir a fronteira de integração entre catálogos de provedores e a pesquisa unificada, sem criar uma segunda fonte de dados.

## Implementação
- `HomeCatalogSourceEntry` representa um registro recebido de uma fonte real.
- `HomeCatalogAdapter.adapt` normaliza texto e gêneros e qualifica o ID com a chave da fonte, evitando colisões entre provedores.
- `HomeCatalogAdapter.merge` combina listas preservando a ordem e mantendo a primeira ocorrência de cada ID qualificado.
- `ALL` é tratado apenas como filtro e não pode ser usado como formato de conteúdo.
- Testes cobrem normalização, qualificação de IDs, deduplicação e rejeição de formato inválido.

## Limites
Esta etapa entrega o contrato e os adaptadores puros. Não conecta ainda esses adaptadores a repositórios de extensões, fontes ou serviços externos; os chamadores devem fornecer os registros obtidos desses repositórios. Não são fabricados títulos, gêneros, URLs ou recomendações.
