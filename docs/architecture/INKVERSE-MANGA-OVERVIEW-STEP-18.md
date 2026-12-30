# Etapa 18 — Visão geral INKVERSE na tela da obra

A tela de detalhes existente do projeto já era responsável por capa, sinopse, capítulos, ações e retomada de leitura. Esta etapa evita criar uma segunda tela paralela: acrescenta um cartão INKVERSE aos layouts compacto e tablet da tela existente.

## Dados apresentados

- Formato: calculado por `ReadContentClassifier`, incluindo o override manual armazenado nas notas.
- Progresso: capítulos lidos divididos pelo total de capítulos presentes na lista carregada pela tela.
- Estado vazio: quando nenhum capítulo está disponível, o cartão informa que o progresso está indisponível.

## Limites

O total corresponde aos capítulos atualmente carregados pela tela, não a um histórico paginado completo. O cartão não exibe página atual, último capítulo lido ou estatísticas de anime. O botão de continuar lendo continua sendo o fluxo legado já existente.

## Arquivos

- `app/src/main/java/eu/kanade/presentation/manga/InkverseMangaOverview.kt`
- `app/src/main/java/eu/kanade/presentation/manga/MangaScreen.kt`
