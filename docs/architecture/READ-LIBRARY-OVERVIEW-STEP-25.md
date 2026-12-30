# INKVERSE — Etapa 25: resumo da biblioteca

## Objetivo

Apresentar indicadores agregados da biblioteca selecionada sem introduzir uma segunda fonte de dados.

## Alterações

- Adicionado `ReadLibraryOverview` na camada de domínio.
- Criada `ReadLibraryOverviewPolicy` para contar obras, obras em andamento, obras concluídas, capítulos lidos e capítulos totais.
- Adicionado percentual geral calculado pela razão entre capítulos lidos e total conhecido.
- Quando o total de capítulos é zero, o percentual fica indisponível (`null`) em vez de exibir um zero enganoso.
- A tela da biblioteca apresenta os indicadores em cartões compactos com rolagem horizontal, usando os itens da categoria atualmente selecionada.
- Adicionado teste de agregação e do caso sem total de capítulos.

## Limites

- Os indicadores refletem a categoria selecionada, não necessariamente toda a biblioteca de todas as categorias.
- O progresso geral é baseado em capítulos marcados como lidos; páginas parciais não são convertidas em frações de capítulo.
- Obras sem total conhecido continuam incluídas na contagem de obras, mas não ampliam o denominador do percentual.

## Validação

O ZIP foi verificado estruturalmente. A compilação e os testes Gradle precisam ser executados em ambiente com a distribuição Gradle disponível.
