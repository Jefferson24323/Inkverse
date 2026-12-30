# INKVERSE v44 — Integração do progresso unificado

## Escopo

A v43 introduziu o modelo e a política de agregação. Nesta etapa, a integração passa a ler os repositórios já existentes:

- `HistoryRepository` fornece o histórico de capítulos lidos.
- `WatchRepository` fornece os episódios em andamento.
- `UnifiedProgressRepository` adapta ambos para `UnifiedProgressEntry` e aplica `UnifiedProgressFeed`.

## Decisões

- O domínio expõe apenas o contrato `UnifiedProgressRepository`.
- A implementação concreta fica em `:data`, com binding Metro em `AppScope`.
- Os IDs são convertidos para strings e permanecem separados pelo `ProgressMediaType`.
- O timestamp de reprodução é propagado a partir de `anime_history.watched_at`.
- O timestamp de leitura vem de `HistoryWithRelations.readAt`.
- Mangá não tem total de páginas disponível nesse histórico; portanto `total = 0` representa total desconhecido, sem inventar um percentual.

## Limite conhecido

Esta etapa disponibiliza o feed integrado no domínio/dados. A tela unificada de continuar lendo/assistindo e a navegação para o leitor/player ainda precisam ser conectadas na UI.

## Validação

O ZIP deve ser validado no CI com compilação dos módulos `:domain` e `:data`, além dos testes do módulo `:domain`.
