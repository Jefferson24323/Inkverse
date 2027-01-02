# Busca na fonte de anime igual ao AniZen (pacote 334)

Pedido do Jefferson em 2027-01-01 23:24, com prints da
fonte aberta e da busca: "Mude a forma de como procurar
anime pra esse desse jeito" e "Use o site do AniZen como
exemplo".

Estudado no repositorio do AniZen antes de mexer (LICENSE
conferido: Apache 2.0, adaptado com credito). La a busca
na fonte e o SearchToolbar, o mesmo componente da fonte
de manga daqui: tocar na lupa troca o titulo pelo campo
"Pesquisar..." na barra do topo, com voltar, limpar,
busca por voz e as acoes da fonte ao lado; os chips
Popular | Recentes | Filtrar continuam embaixo e o
resultado aparece na mesma tela, sem sair pra outra.

O anime daqui tinha desenho proprio: titulo ficando,
campo arredondado embaixo da barra com botao Buscar ao
lado e rodinha no meio da tela enquanto carregava.
Agora usa o SearchToolbar igual ao manga/AniZen, com
selecao, globo da WebView, grade/lista e menu de tres
pontos preservados, e grade de cartoes de carregamento
enquanto a primeira pagina nao chega, igual ao print.

A logica nao muda: o estado e a busca sao os mesmos,
entao pesquisa que nao some ao voltar dos detalhes
(310), variantes sem resultados (297) e ocultar da
biblioteca sem mentir (318) continuam valendo. Fechar
a busca so esconde o campo, sem apagar o texto nem os
resultados.
