# INKVERSE — Etapa 33: pesquisa na Home

## Escopo

A etapa conecta a pesquisa multi-fonte existente a uma experiência inicial na Home.

## Implementação

- `DiscoveryViewModel` mantém consulta, carregamento, resultado e erro.
- O ViewModel cria provedores a partir das fontes online disponíveis via `SourceManager`.
- `HomeCatalogSearchCoordinator` executa as fontes em paralelo e isola falhas individuais.
- `SecaoDescoberta` apresenta o campo de pesquisa, resumo das fontes e até 12 resultados.
- `InicioTab` incorpora a seção de descoberta.

## Limitações

- A abertura de detalhes ainda não está conectada: os resultados são apresentados como informação, sem navegação para a obra.
- A API `HttpSource` utilizada representa fontes de mangá/quadrinhos; não é uma integração de catálogo de anime.
- Não há filtros interativos de formato/gênero nesta etapa.
- Compilação Android e testes instrumentados devem ser executados em ambiente com dependências Gradle disponíveis.
