# INKVERSE — Etapa 13: taxonomia de biblioteca

## Entrega

- Definidas seções explícitas para Todos, Mangás, Manhwas, Manhuas e HQs.
- Criada política de filtragem por tipo de conteúdo, sem dependência de Compose, banco ou fontes.
- Criado resumo de contagens para alimentar abas e filtros na camada de apresentação.
- Adicionado teste cobrindo filtragem e contagens.

## Limites conhecidos

A classificação depende de `ReadContentType` informado pela origem/adaptador. O adaptador atual de `LibraryManga` ainda classifica os itens como `MANGA`, pois o agregado legado não oferece um campo confiável que diferencie os quatro formatos. Portanto, esta etapa prepara a taxonomia e as regras, mas não classifica automaticamente obras já existentes nem altera as abas visíveis da biblioteca.

## Próxima integração

A camada de dados deverá persistir ou fornecer o tipo de conteúdo por obra. Depois disso, a UI poderá renderizar as seções e contagens sem heurísticas frágeis baseadas no título ou nome da fonte.
