# INKVERSE — Etapa 34: filtros e carregamento progressivo

- A seção de descoberta agora oferece filtros interativos por formato.
- Os gêneros são derivados dos metadados retornados pelas fontes consultadas; nenhum gênero é inventado.
- É possível selecionar mais de um gênero; a política existente exige que todos os gêneros selecionados estejam presentes no item.
- A lista apresenta 12 resultados inicialmente e permite revelar mais 12 por interação.
- A filtragem é local sobre o conjunto de resultados retornado pela pesquisa atual; não representa paginação remota das extensões.
- Capas e navegação para detalhes ainda não foram ligadas porque o contrato atual `HomeCatalogItem` não transporta um identificador de rota/capa tipado.
- A seção de anime não é incluída nos provedores `HttpSource` de mangá.
