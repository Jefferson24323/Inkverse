# INKVERSE — Etapa 26: resumo confiável da Home

## Objetivo

Fortalecer a Home usando somente dados já fornecidos pelos fluxos existentes de histórico e atualizações.

## Alterações

- Adicionado `HomeDashboardSummary`, um snapshot imutável com contagem de obras acessadas recentemente e capítulos novos.
- Adicionada `HomeDashboardPolicy`, que remove IDs duplicados e ignora identificadores negativos.
- A Home agora deriva as contagens por IDs de obras e capítulos, evitando contar várias atualizações da mesma obra como várias obras recentes.
- O texto do cartão inferior foi ajustado para dizer “obras acessadas recentemente”, evitando sugerir que a contagem representa toda a biblioteca.
- Adicionados testes unitários para deduplicação e ausência de dados.

## Limites

- A Home ainda não possui um feed unificado de recomendações; nenhuma recomendação fictícia foi adicionada.
- Os conteúdos exibidos continuam vindo dos ViewModels de histórico, atualizações e das seções de anime já existentes.
- O resumo não substitui nem duplica os repositórios de leitura ou anime.

## Validação

O código e os testes foram adicionados. A execução dos testes e a compilação dependem da disponibilidade da distribuição Gradle configurada no projeto.
