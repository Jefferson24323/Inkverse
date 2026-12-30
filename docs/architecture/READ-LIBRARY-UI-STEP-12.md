# INKVERSE — Etapa 12: progresso visual na biblioteca

## Entrega

A biblioteca existente agora apresenta uma barra de progresso por obra nos três modos de exibição: lista, grade confortável e grade compacta/sem título.

## Fonte dos dados

O percentual é calculado a partir do agregado já utilizado pela biblioteca:

`readCount / totalChapters`

O resultado é limitado ao intervalo de 0% a 100%. A barra não aparece quando `totalChapters` é zero ou desconhecido, evitando exibir um percentual enganoso.

## Limites

- O progresso é por capítulos, não por páginas.
- Não há indicação do capítulo/página exatos, pois esses dados não estão disponíveis no agregado `LibraryManga`.
- O botão de continuar lendo mantém o comportamento atual do aplicativo.
- Esta etapa não substitui a persistência legada nem cria uma segunda fonte de verdade.

## Validação

A alteração foi aplicada diretamente aos componentes Compose usados pela biblioteca. A compilação Android e os testes automatizados ainda precisam ser executados em um ambiente com o Android SDK e dependências configurados.
