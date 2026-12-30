# INKVERSE — Etapa 23: estado de leitura no histórico

## Objetivo

Distinguir o estado do capítulo no histórico sem inferir conclusão apenas pela posição da página.

## Implementação

- A view SQL `historyView` expõe `chapter.user_read` como `chapterRead`.
- A consulta `getLatestHistory` também retorna o mesmo campo para manter compatibilidade com o mapper compartilhado.
- `HistoryWithRelations` e `HistoryMapper` transportam o estado persistido até a interface.
- `HistoryItem` apresenta `Concluído`, `Em andamento` ou `Acessado`.
- A página salva aparece apenas para capítulos não concluídos com índice positivo.

## Regras

- `chapterRead == true`: Concluído.
- `chapterRead == false` e `lastPageRead > 0`: Em andamento.
- `chapterRead == false` e `lastPageRead == 0`: Acessado.

O terceiro estado não é chamado de “Não iniciado”, pois a posição zero também pode representar uma sessão iniciada na primeira página.

## Validação

A estrutura do ZIP é validada após o empacotamento. A compilação Android e a geração SQLDelight dependem do ambiente Gradle e devem ser executadas em ambiente com dependências disponíveis.
