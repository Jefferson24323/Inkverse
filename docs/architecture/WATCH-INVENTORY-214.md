# Inventario das entradas de anime — pacote 214

Fatia 5 da fila da arquitetura e etapa 0 do Plano
Completo SuperApp: mapear onde o anime entra hoje,
antes de qualquer aba WATCH dedicada. Somente leitura
do codigo atual; nenhuma tela, rota ou dado mudou.

## Contrato existente

- `:feature:watch` expoe `WatchContentType`
  (ANIME/MOVIE/SERIES) e `WatchRoute`
  (Discover/Library/Details/Player) em
  `WatchFeatureContract.kt` — contrato, sem UI propria.
- Navegacao de dominio ja conhece a secao WATCH
  (`InkverseNavigation`), mas nao ha aba dedicada de
  proposito: o desenho atual, pedido pelo proprietario,
  e a divisao Mangas | Animes dentro das telas
  existentes, com paridade total entre os lados.
- Dominio Watch em `:domain`
  (`WatchDomain`, `WatchPlaybackSession`) e dados em
  `:data` (`WatchRepositoryImpl`) sobre as tabelas
  `anime*` existentes; player grava pelo
  `WatchRepository` desde o pacote 213.

## Entradas de anime hoje

| Entrada | Onde mora |
|---|---|
| Inicio: continuar assistindo, temporada, recomendados, calendario | Home (`AnimesTemporada`, continuidade unificada) |
| Biblioteca de Animes (categorias, pastas, filtros, selecao em lote) | `AnimeBiblioteca` |
| Atualizacoes de anime + notificacao por obra | `AnimeAtualizacoes`, `AnimeAtualizacaoAutomatica` |
| Historico Animes e aba Tudo | `AnimeHistorico` |
| Navegar Animes: Fontes, Extensoes, Migrar, lojas, busca global/unificada, Feed | `AnimeBrowseTab`, `AnimeFontesTab`, `AnimeExtensoesTab`, `AnimeMigrarTab`, `AnimeBuscaGlobal`, `AnimeFeed` |
| Detalhes do anime e episodios | `AnimeDetailsScreen`, `AnimeDetalhesFinos` |
| Player MPV, Chromecast, controles de midia | `ui/player` (`PlayerActivity`, `ChromecastPlayer`, `ControlesMidiaPlayer`) |
| Downloads de anime (fila, exportar, baixar novos) | `AnimeDownloads`, `AnimeDownloadsScreen`, `BaixarNovosAutomaticoAnime`, `ExportarEpisodioAnime` |
| Mais: estatisticas/perfil somando anime, diagnostico, testar fontes, limpar banco | telas de estatisticas, `AnimeDiagnostico`, `AnimeLimparBanco` |
| Backup/restauracao de anime e do Navegar | `AnimeBackupCreator`, `AnimeRestorer`, `BackupAnime` |
| Trackers (AniList, MyAnimeList, Kitsu, Shikimori, Bangumi, Simkl) | `AnimeTrackers`, `AnimeMonitoramento` |
| Widget de proximos episodios, atalhos do icone, deeplink e URL compartilhada | widget, atalhos e resolucao de link (pacote 205) |
| Configuracoes de player e de anime | `SettingsPlayerScreen`, `PlayerPreferencias`, `BuscaAnimePreferencias` |

## Conclusao e recomendacao

O anime ja entra por todas as telas principais com
paridade com o manga; uma aba WATCH dedicada hoje
duplicaria Biblioteca/Historico/Navegar de animes e
quebraria a divisao Mangas | Animes que o proprietario
pediu. Recomendacao registrada: **nao criar a aba
agora**. Se um dia ele quiser a aba (ou a navegacao do
plano, Inicio/Explorar/Biblioteca/Comunidade/Perfil),
as rotas do contrato Watch ja existem e os adaptadores
em `app` (proxima fatia) sao o caminho, uma secao de
cada vez, sem mover as telas de anime de lugar.
