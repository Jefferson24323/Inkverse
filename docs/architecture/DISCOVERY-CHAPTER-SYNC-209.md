# INKVERSE pacote 209 — capítulos da descoberta sincronizados e abertura direta

## Objetivo
Fechar o limite explícito da etapa 39: a ação **Abrir** de cada capítulo da
descoberta encaminhava pra ficha padrão, sem sincronizar a lista remota nem
abrir aquele capítulo.

## Implementação
- Tocar em **Abrir** num capítulo persiste a obra pelo `NetworkToLocalManga`
  existente, marcando o favorito (sem isso ela não entra na biblioteca).
- Se o capítulo ainda não existe no banco local, sincroniza com a fonte pelo
  `UpdateMangaFromRemote` (detalhes + capítulos, busca manual), que usa o
  `SyncChaptersWithSource` — lido, progresso, marcadores e histórico são
  preservados pela sincronização normal, sem função duplicada.
- O capítulo local é achado pelo endereço (`GetChapterByUrlAndMangaId`, o
  mesmo caminho do deeplink) e aberto direto no leitor
  (`ReaderActivity.newIntent`), igual ao toque num capítulo da ficha padrão.
- Capítulo já sincronizado abre sem buscar de novo. Falha de rede/fonte
  mostra o motivo na tela e não abre obra nem capítulo errado; cancelar a
  tela cancela o trabalho (CancellationException relançada).
- O botão principal continua abrindo a ficha padrão; os outros layouts e o
  lado anime não mudam. Nenhum dado, biblioteca, histórico ou progresso é
  apagado; sem migração.

## Fatias da arquitetura restantes (fila, uma de cada vez)
1. Esconder o marcador de formato das anotações e/ou menu individual por capa.
2. Consulta do último capítulo + retomada na biblioteca com timestamp real.
3. Adaptador MPV ↔ WatchRepository fora da thread principal.
4. Inventário das entradas de anime antes da aba WATCH dedicada.
5. Adaptadores em `app` traduzindo destinos pras rotas atuais, uma seção de cada vez.
6. Adaptadores concretos de anime pro catálogo unificado.
7. UI consumindo `HomePresentation`.
