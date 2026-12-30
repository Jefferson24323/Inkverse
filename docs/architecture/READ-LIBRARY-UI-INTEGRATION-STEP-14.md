# INKVERSE — Etapa 14: filtros de formato na biblioteca

## Implementado
- Adicionada uma segunda faixa de abas para Todos, Mangás, Manhwas, Manhuas e HQs na biblioteca Compose existente.
- Os contadores são calculados a partir dos itens da categoria atualmente selecionada.
- O filtro de formato atua sobre a lista exibida sem substituir nem modificar as categorias personalizadas existentes.
- A classificação usa `ReadLibraryEntryMapper`, mantendo a camada visual desacoplada do modelo legado.

## Limitação conhecida
O modelo `LibraryManga` disponível nesta integração não contém um campo confiável de formato editorial. O mapper atual classifica os registros como `MANGA`; por isso, nesta etapa, Mangás recebe os itens atuais e Manhwas, Manhuas e HQs aparecem com contagem zero até existir classificação explícita por metadados/origem ou escolha manual persistida. Não inferimos o formato pelo título.

## Validação
A estrutura do ZIP foi verificada. Build e testes Gradle não foram executados nesta etapa.
