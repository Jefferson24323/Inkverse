# INKVERSE — Etapa 32: adaptador de pesquisa para fontes instaladas

## Implementação

- Adicionado `InstalledSourceHomeSearchProvider`, que executa a pesquisa de uma `HttpSource` instalada usando a API nativa `getSearchManga`.
- Os resultados são convertidos para `HomeCatalogSourceEntry`, preservando a identidade da fonte e a URL relativa do item como identificador dentro da fonte.
- Gêneros e autoria são transportados para o modelo unificado; a classificação de formato reutiliza `ReadContentClassifier`.
- Adicionado `InstalledSourceHomeSearchProviderFactory`, que obtém as fontes online atualmente carregadas por `SourceManager`.
- A chamada de rede ocorre em `Dispatchers.IO`.

## Limites

- Esta etapa entrega o adaptador e a fábrica; ainda é necessário injetá-los em um ViewModel/rota de descoberta para expor a pesquisa na interface.
- A classificação usa os metadados fornecidos pela fonte e as regras existentes. Não garante classificação perfeita quando os metadados são incompletos.
- Animes não são incluídos: `SourceManager.getOnlineSources()` fornece fontes de catálogo de mangás (`HttpSource`), não um catálogo de anime.
- Não foi executada compilação Android nem teste instrumentado nesta etapa.
