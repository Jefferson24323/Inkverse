# INKVERSE pacote 210 — marcador de formato escondido e classificar individual

## Objetivo
O override manual de formato (pacotes 116–121) guarda o marcador
`[[INKVERSE_CONTENT_TYPE:...]]` em `Manga.notes`, e ele aparecia nas
anotações da obra. Esta fatia esconde o marcador de toda exibição/edição
de anotações sem perder a classificação, e põe o classificar individual
na ficha da obra (antes só existia em lote, na seleção da biblioteca).

## Implementação
- `ReadContentTypeOverride.visibleNotes(notes)` devolve só o texto do
  usuário; `write` reusa a mesma limpeza. O marcador continua guardado
  em `notes` (backup e migração levam junto, como antes), então a
  classificação segue valendo nas abas de formato sem migração.
- Descrição da obra (celular e tablet) mostra `visibleNotes`.
- Editor de anotações abre com o texto visível; o ViewModel guarda o
  formato classificado fora do texto e, ao salvar, regrava o marcador
  por cima do texto editado — editar a nota nunca apaga a classificação
  nem mostra o marcador.
- Busca da biblioteca pelo campo de anotações procura só no texto
  visível (o marcador não casa mais com a busca).
- Cartão INKVERSE da obra: tocar em **Classificar: <formato>** abre o
  mesmo diálogo do lote (Mangá/Manhwa/Manhua/HQ/Automático, já marcado
  no formato salvo) e salva pelo `MangaViewModel`, preservando as
  anotações. Textos fixos em português, padrão já registrado dessa tela
  (limite do pacote 75).
- Teste novo em `ReadContentTypeOverrideTest` cobrindo esconder sem
  perder o tipo e editar/salvar mantendo a classificação.
- Nenhum dado, biblioteca, histórico ou progresso é apagado; sem
  migração; o lado anime e os outros layouts não mudam.

## Fatias da arquitetura restantes (fila, uma de cada vez)
1. Consulta do último capítulo + retomada na biblioteca com timestamp real.
2. Adaptador MPV ↔ WatchRepository fora da thread principal.
3. Inventário das entradas de anime antes da aba WATCH dedicada.
4. Adaptadores em `app` traduzindo destinos pras rotas atuais, uma seção de cada vez.
5. Adaptadores concretos de anime pro catálogo unificado.
6. UI consumindo `HomePresentation`.
