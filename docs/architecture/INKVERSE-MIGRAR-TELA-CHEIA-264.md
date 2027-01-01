# INKVERSE — migrar em tela cheia (pacote 264)

Pedido do Jefferson em 2027-01-01, com print da
tela "Migrar de WatchAnimeHentai" (914 animes na
biblioteca nesta fonte): "Consegue aumentar isso,
tipo deixa tela cheia".

## Como era

- `AlertDialog` estreito, lista com altura fixa de
  320dp e corte nos primeiros 200, com o aviso
  "Mostrando os primeiros 200. Use a busca pra
  achar o anime."

## Correcao

- A tela virou `Dialog` de tela cheia
  (`usePlatformDefaultWidth = false` + `Surface`
  `fillMaxSize`): titulo, busca pelo titulo,
  selecionar todos/limpar selecao e a lista
  ocupando a altura inteira, com Fechar e Migrar
  selecionados fixos embaixo.
- Corte de 200 removido: a `LazyColumn` so compoe
  os itens visiveis, entao a lista inteira da
  fonte rola sem travar mesmo com a biblioteca
  dele; o aviso dos 200 saiu junto. Busca,
  selecao em lote e botao i iguais.
- Paridade: o lado manga ja e tela cheia
  (`MigrationListScreen`, Scaffold com lista na
  tela inteira) — conferido no codigo, nada a
  mudar la. Sem migracao, nada apagado.
