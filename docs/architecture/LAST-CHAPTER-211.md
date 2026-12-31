# INKVERSE pacote 211 — último capítulo e retomada com horário real

## Objetivo
Fechar a fatia 3 da fila da arquitetura: consulta do último
capítulo + retomada na biblioteca com timestamp real.

## O que entrou
- Consulta agregada `getLatestReadChapterPerLibraryManga`
  (history.sq): uma passada devolve, por obra da biblioteca,
  o capítulo do maior `read_at` real do histórico (desempate
  pelo registro mais novo), com nome, número, página salva e
  se está concluído. Sem `read_at` não entra — nenhuma data
  é inventada. Sem migração e sem mudar a `libraryView`.
- `HistoryRepository.getLatestReadChapterPerLibraryManga()`
  expõe o mapa por obra; a Biblioteca monta os itens fora da
  thread da tela (`Dispatchers.Default`) e cada item carrega
  o último capítulo.
- Biblioteca (lista e grade confortável) mostra
  "Último: Cap. N • pág. P • dd/MM HH:mm" com dados reais;
  capítulo concluído não mostra página e sem número usa o
  nome do capítulo. Nenhum percentual novo é inventado (a
  barra existente continua sendo lidos/total).
- Continuar lendo escolhe entre capítulos parciais o de
  maior `read_at` real; sem histórico, cai na ordem da fonte
  como antes. O mapper da biblioteca de leitura agora recebe
  capítulo/página/horário reais em vez de vazio.

## Limites
- Grade compacta (só capa) não mostra o subtítulo, por falta
  de espaço; lista e grade confortável mostram.
- Histórico apagado/resetado (`read_at` nulo) não gera
  último capítulo: a obra volta a não mostrar a linha.

## Fatias da arquitetura restantes (fila, uma de cada vez)
1. Adaptador MPV ↔ WatchRepository fora da thread principal.
2. Inventário das entradas de anime antes da aba WATCH dedicada.
3. Adaptadores em `app` traduzindo destinos pras rotas atuais, uma seção de cada vez.
4. Adaptadores concretos de anime pro catálogo unificado.
5. UI consumindo `HomePresentation`.
