# INKVERSE — Etapa 11: ponte entre a biblioteca existente e o domínio de leitura

## Implementado

- Adicionado `ReadLibraryEntryMapper` no módulo `app`.
- O adaptador converte `LibraryManga` para `ReadLibraryEntry`, usando contagem total/lida/não lida e data da última leitura já presentes no agregado atual.
- Valores numéricos são limitados ao intervalo `Int` para respeitar o contrato do domínio.
- Títulos vazios recebem um rótulo neutro.
- O tipo atual é `MANGA`, pois o modelo `LibraryManga` existente não diferencia de forma confiável mangá, manhwa, manhua e HQ.

## Limites deliberados

- O agregado `LibraryManga` não fornece o ID do último capítulo nem a última página. Por isso o adaptador não inventa esses dados e deixa `lastChapterId` nulo e `lastPageNumber` em zero.
- O mapper é uma ponte de dados; não altera a tela Compose, não injeta um novo fluxo no `LibraryViewModel` e não cria uma segunda fonte de verdade.
- A próxima integração deve obter o capítulo/página a partir do histórico real e então expor um fluxo agregado no `LibraryViewModel`.

## Validação

- Revisão estática do tipo de origem e do contrato de destino.
- Build Gradle e testes automatizados não executados neste ambiente.
