# INKVERSE v38 — Integração da descoberta com a biblioteca

## Objetivo
Conectar a tela de detalhes de uma obra encontrada em uma fonte online ao armazenamento e à ficha padrão de mangá do INKVERSE.

## Fluxo implementado
1. A tela consulta `HttpSource.fetchMangaDetails` e recebe um `SManga`.
2. Ao solicitar a inclusão, converte o modelo com `SManga.toDomainManga(sourceId)`.
3. Persiste pelo interactor `NetworkToLocalManga`, que delega a inserção ao `MangaRepository`.
4. Com a obra persistida, navega para `MangaRoute(localManga.id, true)`, reutilizando a tela padrão.
5. Durante a operação, a ação fica desabilitada e apresenta estado de carregamento; falhas são exibidas na tela.

## Limites
- O comportamento de duplicatas depende da implementação já existente de `MangaRepository.insertNetworkManga`.
- A lista de capítulos exibida na tela de descoberta ainda não abre um capítulo individual diretamente. A leitura deve ser iniciada pelo fluxo padrão da ficha da obra.
- A compilação precisa ser confirmada em ambiente com a distribuição Gradle 9.9.4 disponível.
