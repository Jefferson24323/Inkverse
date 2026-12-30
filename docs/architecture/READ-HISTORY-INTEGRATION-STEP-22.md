# INKVERSE — Etapa 22: numeração correta da página no histórico

## Objetivo

Alinhar a página exibida na tela de histórico com a posição usada pelo leitor.

## Implementação

- A coluna `chapter.user_last_page_read` é um índice de página baseado em zero, conforme o estado persistido consumido pelo leitor.
- O histórico já ocultava a indicação quando o valor era zero, pois esse valor também representa capítulo sem progresso distinguível.
- Para valores positivos, `HistoryItem` agora usa `ReadHistoryPolicy.toVisiblePageNumber`, convertendo o índice salvo para numeração humana baseada em um.
- Exemplo: índice salvo `7` passa a ser exibido como `Página 8`.
- A regra de conversão existente é reutilizada; não foi criada uma segunda implementação.

## Retomada

O clique no item do histórico continua usando `GetNextChapters`: se o capítulo histórico ainda não está marcado como concluído, ele é o primeiro candidato; o `ReaderActivity` restaura `lastPageRead` persistido. Se estiver concluído, o fluxo segue para o próximo capítulo disponível.

## Limitações

O valor zero não permite distinguir, por si só, entre capítulo ainda não iniciado e leitura salva na primeira página. Por isso, a indicação visual continua omitida nesse caso. Esta etapa não altera a persistência nem a lógica de seleção do capítulo.

## Validação

A regra de conversão possui teste unitário existente em `ReadHistoryTest` cobrindo índices negativos, zero e positivos. A compilação Android depende de acesso às distribuições e dependências Gradle e deve ser executada em ambiente com rede/dependências disponíveis.
