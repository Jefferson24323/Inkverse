# Atualizacoes mostra e o numero some ao ver (322)

Ele mandou a tela Atualizacoes de animes
vazia, filtro Nao iniciados selecionado e
selo 68 na aba Historico, e pediu pra
mostrar a atualizacao e o numero sumir
quando ver.

Causa: o selo da barra soma os dois lados
nao vistos (321). A tela de animes estava
vazia de verdade e abrir ela ja zerava a
parte de anime; os 68 eram capitulos de
manga ainda nao vistos, e nada na tela
dizia isso. Filtro escondendo tudo tambem
nao tinha saida na tela.

Correcao: tela vazia com numero na barra
avisa quantos sao do outro lado e o botao
leva direto pras Atualizacoes dele, nos
dois lados. Filtro que esconde tudo ganha
Mostrar todos nos dois lados. Ver zera a
parte daquele lado ao abrir e, no anime,
quando a atualizacao termina com a tela
aberta; Limpar tudo tambem zera. A lista
das atualizacoes nao apaga, so o numero
de nao vistos some.
