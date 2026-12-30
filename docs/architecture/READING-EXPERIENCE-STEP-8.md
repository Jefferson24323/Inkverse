# INKVERSE — etapa 8: base da experiência de leitura

## O que foi adicionado

- Contratos de layout (`PAGED` e `CONTINUOUS`) e direção de leitura (`LEFT_TO_RIGHT`, `RIGHT_TO_LEFT`, `VERTICAL`).
- `ReadProgressSnapshot`, um registro imutável de conteúdo, capítulo, página e duração da sessão.
- `ReadProgressPolicy`, com normalização de índice, cálculo de progresso e regra de conclusão de 90%.
- Testes unitários para limites de páginas, progresso, conclusão e sanitização dos dados.

## Limites desta etapa

Esta etapa adiciona regras puras no módulo `feature:read`. Ela não altera o `ReaderActivity`, os viewers existentes, os repositórios SQLDelight ou a persistência real do histórico. Os enums ainda não estão ligados aos controles de interface nem às preferências existentes. A integração deverá ser feita por um adaptador no módulo `app`, preservando os leitores paginado e vertical já existentes.

## Validação

Os arquivos foram revisados e o ZIP foi verificado estruturalmente. Os testes e a compilação Gradle não foram executados neste ambiente.
