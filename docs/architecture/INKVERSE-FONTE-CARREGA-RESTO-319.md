# Fonte de anime carrega o resto (319)

Ele mandou um print da fonte MissAV com um
titulo so na grade e o resto da tela vazio:
"Nao ta carregando as outras".

Causa: nao e o teto de paginas do ocultar,
tirado no pacote 318, que so procura quando
nenhum titulo esta visivel. Com poucos
visiveis a grade nao enche a tela e o
gatilho de rolagem usava
distinctUntilChanged: perto do fim virava
verdadeiro uma vez, pedia uma pagina e,
continuando verdadeiro, bloqueava as
seguintes. A fonte parava sem erro nem
aviso.

Correcao: gatilho da grade e da lista sem
distinctUntilChanged, reiniciando a cada
pagina e a cada mudanca de visiveis, sem
pedir de novo com erro de paginacao aberto.
Pagina repetida ou vazia continua parando
(269) e erro continua com motivo e tentar
de novo. Poucos visiveis com proxima pagina
ganham Carregar mais; fonte que acabou diz
que e o fim da lista, com Atualizar. O lado
manga ja pagina pelo Paging, que repete o
append sozinho, e nao muda.
