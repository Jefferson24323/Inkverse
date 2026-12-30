# INKVERSE — Etapa 24: estado confiável da biblioteca

## Objetivo

Consolidar a regra de estado da obra na camada de domínio, sem criar outra fonte de progresso.

## Alterações

- Adicionado `ReadLibraryStatus`: `NOT_STARTED`, `IN_PROGRESS`, `COMPLETED` e `UNKNOWN`.
- Um capítulo com página salva pode classificar a obra como `IN_PROGRESS`, mesmo que nenhum capítulo esteja marcado como concluído.
- Obras sem total de capítulos e sem página salva ficam em `UNKNOWN`, evitando declarar que estão não iniciadas ou concluídas sem dados suficientes.
- Filtros `IN_PROGRESS` e `COMPLETED` agora reutilizam o estado derivado.
- Adicionado `progressPercent` para apresentação compacta, baseado somente nos contadores já existentes.
- Adicionados testes para leitura parcial antes da conclusão do primeiro capítulo e para totais indisponíveis.

## Limites

O agregador `LibraryManga` não fornece capítulo atual nem página salva por capítulo. Portanto, esta etapa não inventa esses dados nem habilita retomada por obra quando o identificador do capítulo não está disponível. A integração visual detalhada permanece para uma etapa posterior.

## Validação

O ZIP foi verificado estruturalmente. A execução dos testes Gradle depende de ambiente com a distribuição Gradle configurada e acessível.
