# Adaptadores de anime do catalogo unificado — pacote 216

Fatia da fila da arquitetura: a descoberta unificada do
Inicio (pacotes 129-142) so buscava nas fontes de manga
instaladas. O formato ANIME ja existia no catalogo
(`HomeCatalogFormat.ANIME`, com rotulo na tela), mas sem
adaptador: nenhum resultado de anime entrava.

## O que o 216 fez

- `InstalledAnimeSourceHomeSearchProvider` (novo, em
  `ui/inicio/discovery`): uma fonte de anime instalada
  vira provedora do mesmo catalogo, chave
  `anime:<id da fonte>` pra nao colidir com o id numerico
  da fonte de manga, selo Anime, capa, generos e nome da
  fonte (com 18+ quando adulta) no cartao.
- `DiscoveryViewModel` passou a consultar mangas e
  animes na mesma busca; no maximo 4 fontes de anime ao
  mesmo tempo, igual a busca global de anime.
- Toque num resultado de anime abre a ficha certa
  (`AnimeDetailsRoute`); mangas continuam abrindo a
  ficha da descoberta. Campo de busca virou "Pesquisar
  mangas e animes".

## Regras reaproveitadas (nada duplicado)

- Fonte desativada nao entra; fonte 18+ so com
  "Incluir fontes 18+" ligado (mesma preferencia da
  busca global, pacote 163).
- "Ocultar titulos que ja estao na biblioteca" (mesma
  opcao do manga, pacote 192) esconde anime ja salvo.
- A busca nao grava historico, assistido nem ultima
  fonte: modo anonimo nao tem o que pausar aqui.
  `lembrarAnime` e cache em memoria pra ficha abrir,
  igual a busca global.
- Filtros uteis da fonte (sem cabecalho/separador),
  `chamarFonte` com timeout e `sanitizarAnimes`: os
  mesmos caminhos da busca global.
