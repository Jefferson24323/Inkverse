# INKVERSE — Etapa 21: posição da página no histórico

## Objetivo

Exibir no histórico de leitura a última página persistida para cada capítulo registrado, sem criar uma segunda fonte de dados.

## Implementação

- A view SQL `historyView` agora expõe `chapter.user_last_page_read` como `lastPageRead`.
- As consultas `history` e `getLatestHistory` retornam esse campo.
- `HistoryWithRelations` e `HistoryMapper` transportam a posição até a camada de apresentação.
- `HistoryItem` mostra `Página N` quando a posição persistida é maior que zero.
- Os dados de preview foram atualizados.

## Regras e limites

- O valor exibido é o campo persistido `user_last_page_read` do capítulo, não uma contagem estimada de páginas.
- A tela não informa total de páginas nem percentual, pois a fonte consultada não fornece um total confiável para esse histórico.
- Entradas sem progresso salvo continuam exibindo apenas obra, capítulo e data.
- A data continua sendo `history.read_at`; esta etapa não inventa timestamp de abertura de página.

## Validação

A integridade do ZIP de origem foi verificada antes da edição. A compilação e os testes automatizados precisam ser executados em ambiente com dependências Gradle disponíveis; não foram considerados aprovados nesta etapa.
