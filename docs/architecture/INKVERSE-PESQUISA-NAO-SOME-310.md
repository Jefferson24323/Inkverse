# INKVERSE pacote 310 - pesquisa nao some
# ao clicar e voltar

Jefferson relatou em 2027-01-01 18:02 que,
pesquisando uma fonte na aba Animes, ao
clicar pra ver e voltar o texto sumia e
tinha que escrever de novo, e pediu
corrigir em tudo que e pesquisar.

Causa: o estado do Navegar de animes
(pesquisa de Fontes, Extensoes e Migrar)
morava em remember local do BrowseTab e
era descartado ao abrir a fonte. O mesmo
remember local segurava a busca da
Biblioteca e do Historico de animes e a
busca de anime dentro do Migrar. No
Historico de manga o texto ja ficava no
ViewModel, mas o campo nascia fechado.

Correcao no padrao dos pacotes 266 e 276:
estado segurado pelo ViewModel da entrada
de navegacao; filtro de fonte do Migrar
(um e em lote) guardado com
rememberSaveable; campo do Historico de
manga abrindo com o texto guardado.

Ja estavam certos e nao mudaram: fonte de
anime (266), busca global e unica (276) e,
no manga, Biblioteca, Historico,
Extensoes, busca global, fonte aberta e
Migrar, todos com estado em ViewModel.
